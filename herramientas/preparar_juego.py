"""
preparar_juego.py — Prepara un juego de Godot para la galería del taller.

Hace solo, en un paso, lo que dice docs/como-publicar-un-juego.md:
  1. Revisa la versión de Godot del proyecto.
  2. Crea la configuración de exportación si falta (Windows, y opcionalmente Linux y Web).
  3. Exporta los ejecutables con Godot sin abrir el editor.
  4. Arma los .zip para subir a Drive (ejecutables, versión web y proyecto sin la carpeta .godot).
  5. Calcula el SHA-256 de los ejecutables.
  6. (Opcional) Saca una portada del juego andando.
  7. (Opcional) Agrega o actualiza el juego en data/juegos.json.

Uso (desde la carpeta de la galería, en PowerShell):

    python herramientas\\preparar_juego.py "C:\\ruta\\al\\proyecto" [opciones]

Opciones:
    --id ID        Nombre corto del juego (por defecto, el nombre de la carpeta).
    --linux        Exportar también para Linux.
    --web          Exportar también la versión para jugar en el navegador.
    --portada      Abrir el juego unos segundos y guardar una imagen como portada.
    --agregar      Agregar/actualizar el juego en data/juegos.json (no pisa links,
                   autores ni textos que ya estén cargados).
    --godot RUTA   Ejecutable de Godot a usar (por defecto C:\\Godot\\4.5.1\\...).
    --salida RUTA  Carpeta donde dejar los .zip (por defecto C:\\Godot\\ParaDrive).

Ejemplo completo:

    python herramientas\\preparar_juego.py "C:\\Users\\MiniLab\\Documents\\Proyectos-alumnos\\slender-lucho-tt" --linux --web --portada --agregar
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

GALERIA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GODOT_POR_DEFECTO = r"C:\Godot\4.5.1\Godot_v4.5.1-stable_win64_console.exe"
EXPORTADOS = r"C:\Godot\Exportados"
SALIDA_POR_DEFECTO = r"C:\Godot\ParaDrive"
SITIO = "https://luigonzarat.github.io/galeria-taller-godot/"

# Carpetas que nunca van en el zip del proyecto
EXCLUIR_DEL_PROYECTO = {".godot", ".import", ".git", "android", "build", "builds", "export", "exports"}
# Archivos de exportaciones viejas que no hacen falta en el proyecto
EXTENSIONES_EXCLUIDAS = (".exe", ".pck", ".x86_64", ".zip")

PRESETS = {
    "Windows Desktop": {
        "platform": "Windows Desktop",
        "carpeta": "windows",
        "archivo": "{id}.exe",
        "opciones": {
            "custom_template/debug": '""',
            "custom_template/release": '""',
            "debug/export_console_wrapper": "0",
            "binary_format/embed_pck": "true",
            "texture_format/s3tc_bptc": "true",
            "texture_format/etc2_astc": "false",
            "binary_format/architecture": '"x86_64"',
            "codesign/enable": "false",
            "application/modify_resources": "false",
        },
    },
    "Linux": {
        "platform": "Linux",
        "carpeta": "linux",
        "archivo": "{id}.x86_64",
        "opciones": {
            "custom_template/debug": '""',
            "custom_template/release": '""',
            "debug/export_console_wrapper": "0",
            "binary_format/embed_pck": "true",
            "texture_format/s3tc_bptc": "true",
            "texture_format/etc2_astc": "false",
            "binary_format/architecture": '"x86_64"',
        },
    },
    "Web": {
        "platform": "Web",
        "carpeta": "web",
        "archivo": "index.html",
        "opciones": {
            "custom_template/debug": '""',
            "custom_template/release": '""',
            # Sin hilos: así funciona en GitHub Pages e itch.io sin configuraciones especiales
            "variant/extensions_support": "true",
            "variant/thread_support": "false",
            "vram_texture_compression/for_desktop": "true",
            "vram_texture_compression/for_mobile": "false",
            "html/export_icon": "true",
            "html/canvas_resize_policy": "2",
            "html/focus_canvas_on_start": "true",
            "html/experimental_virtual_keyboard": "false",
            "progressive_web_app/enabled": "false",
        },
    },
}


# ---------------------------------------------------------------- utilidades

def aviso(texto):
    print("  ⚠️  " + texto)


def paso(texto):
    print("\n▶ " + texto)


def tamanio_legible(bytes_):
    mb = bytes_ / 1024 / 1024
    if mb >= 1024:
        return f"{mb / 1024:.1f} GB".replace(".", ",")
    if mb >= 10:
        return f"{mb:.0f} MB"
    return f"{mb:.1f} MB".replace(".", ",")


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    return h.hexdigest().upper()


def a_id(texto):
    texto = texto.lower()
    for a, b in zip("áéíóúüñ", "aeiouun"):
        texto = texto.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", texto).strip("-")


def leer_project_godot(proyecto):
    ruta = os.path.join(proyecto, "project.godot")
    if not os.path.isfile(ruta):
        sys.exit(f"No encontré project.godot en {proyecto}")
    texto = open(ruta, encoding="utf-8").read()
    nombre = re.search(r'config/name="([^"]*)"', texto)
    version = re.search(r'config/features=PackedStringArray\("(\d+\.\d+)"', texto)
    return (nombre.group(1) if nombre else os.path.basename(proyecto),
            version.group(1) if version else None)


def config_galeria():
    with open(os.path.join(GALERIA, "data", "config.json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------- export_presets.cfg

def asegurar_presets(proyecto, id_juego, plataformas):
    """Agrega a export_presets.cfg los presets que falten, sin tocar los existentes."""
    ruta = os.path.join(proyecto, "export_presets.cfg")
    texto = open(ruta, encoding="utf-8").read() if os.path.isfile(ruta) else ""
    existentes = set(re.findall(r'^name="([^"]*)"', texto, flags=re.M))
    indices = [int(n) for n in re.findall(r"^\[preset\.(\d+)\]", texto, flags=re.M)]
    siguiente = max(indices) + 1 if indices else 0

    agregados = []
    for nombre in plataformas:
        if nombre in existentes:
            continue
        p = PRESETS[nombre]
        destino = os.path.join(EXPORTADOS, id_juego, p["carpeta"], p["archivo"].format(id=id_juego))
        bloque = [
            f"[preset.{siguiente}]", "",
            f'name="{nombre}"', f'platform="{p["platform"]}"',
            "runnable=true", "advanced_options=false", "dedicated_server=false",
            'custom_features=""', 'export_filter="all_resources"', 'include_filter=""',
            'exclude_filter="demo/*"' if os.path.isdir(os.path.join(proyecto, "demo")) else 'exclude_filter=""',
            f'export_path="{os.path.relpath(destino, proyecto).replace(os.sep, "/")}"',
            "patches=PackedStringArray()", 'encryption_include_filters=""',
            'encryption_exclude_filters=""', "seed=0", "encrypt_pck=false",
            "encrypt_directory=false", "script_export_mode=2", "",
            f"[preset.{siguiente}.options]", "",
        ] + [f"{k}={v}" for k, v in p["opciones"].items()]
        texto = texto.rstrip("\n") + ("\n\n" if texto.strip() else "") + "\n".join(bloque) + "\n"
        agregados.append(nombre)
        siguiente += 1

    if agregados:
        with open(ruta, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        print("  Configuración de exportación agregada: " + ", ".join(agregados))
        if os.path.isdir(os.path.join(proyecto, "demo")):
            print("  (La carpeta demo/ queda afuera de la exportación.)")
    else:
        print("  La configuración de exportación ya estaba.")


# ------------------------------------------------------------------- exportar

def correr_godot(godot, args, log):
    with open(log, "a", encoding="utf-8", errors="replace") as salida:
        salida.write("\n$ godot " + " ".join(args) + "\n")
        salida.flush()
        return subprocess.run([godot] + args, stdout=salida, stderr=subprocess.STDOUT).returncode


def exportar(godot, proyecto, id_juego, nombre_preset, log):
    p = PRESETS[nombre_preset]
    carpeta = os.path.join(EXPORTADOS, id_juego, p["carpeta"])
    if os.path.isdir(carpeta):
        shutil.rmtree(carpeta)
    os.makedirs(carpeta)
    destino = os.path.join(carpeta, p["archivo"].format(id=id_juego))
    codigo = correr_godot(godot, ["--headless", "--path", proyecto, "--export-release", nombre_preset, destino], log)
    if codigo != 0 or not os.path.isfile(destino):
        sys.exit(f"Falló la exportación para {nombre_preset}. Mirá el registro: {log}")
    return carpeta, destino


def escribir_leeme(id_juego, titulo):
    """Usa Exportados/<id>/LEEME.txt si el profe ya lo escribió; si no, crea uno básico."""
    ruta = os.path.join(EXPORTADOS, id_juego, "LEEME.txt")
    if not os.path.isfile(ruta):
        texto = (
            f"{titulo.upper()}\r\n"
            "Juego hecho en el Taller de Videojuegos con Godot.\r\n\r\n"
            "CONTROLES Y DESCRIPCIÓN\r\n"
            f"  {SITIO}juego.html?id={id_juego}\r\n\r\n"
            "IMPORTANTE\r\n"
            "- Extraé el .zip completo antes de abrir el juego. Si hay archivos .dll o .so,\r\n"
            "  tienen que quedar en la misma carpeta que el ejecutable.\r\n"
            "- Si Windows dice \"Windows protegió su PC\", tocá \"Más información\" y\r\n"
            "  después \"Ejecutar de todas formas\". Paso a paso con imágenes:\r\n"
            f"  {SITIO}tutoriales/ejecutar.html\r\n"
        )
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        print(f"  Creé un LEEME.txt básico en {ruta} (podés editarlo y volver a correr el programa).")
    return ruta


# ------------------------------------------------------------------- zips

def zip_carpeta(carpeta, destino_zip, prefijo, extras=(), ejecutables=()):
    """Comprime una carpeta. `prefijo` es la carpeta raíz dentro del zip ("" = sin carpeta)."""
    with zipfile.ZipFile(destino_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for raiz, _, archivos in os.walk(carpeta):
            for a in sorted(archivos):
                ruta = os.path.join(raiz, a)
                nombre = os.path.join(prefijo, os.path.relpath(ruta, carpeta)).replace(os.sep, "/")
                info = zipfile.ZipInfo.from_file(ruta, nombre)
                info.compress_type = zipfile.ZIP_DEFLATED
                if a in ejecutables:  # permiso de ejecución para Linux
                    info.external_attr = 0o100755 << 16
                with open(ruta, "rb") as f:
                    z.writestr(info, f.read(), compresslevel=6)
        for ruta in extras:
            z.write(ruta, os.path.join(prefijo, os.path.basename(ruta)).replace(os.sep, "/"))
    return destino_zip


def zip_proyecto(proyecto, destino_zip, id_juego):
    with zipfile.ZipFile(destino_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for raiz, carpetas, archivos in os.walk(proyecto):
            carpetas[:] = [c for c in carpetas if c.lower() not in EXCLUIR_DEL_PROYECTO]
            for a in archivos:
                if a.lower().endswith(EXTENSIONES_EXCLUIDAS):
                    continue
                ruta = os.path.join(raiz, a)
                z.write(ruta, os.path.join(id_juego, os.path.relpath(ruta, proyecto)))
    return destino_zip


# ------------------------------------------------------------------- portada

def sacar_portada(godot, proyecto, id_juego, log):
    """Corre el juego 8 segundos (sin jugar) y guarda el último cuadro como JPG."""
    editor = godot.replace("_console.exe", ".exe")
    carpeta = os.path.join(EXPORTADOS, id_juego, "portada")
    if os.path.isdir(carpeta):
        shutil.rmtree(carpeta)
    os.makedirs(carpeta)
    correr_godot(editor if os.path.isfile(editor) else godot,
                 ["--path", proyecto, "--resolution", "1280x720", "--fixed-fps", "30",
                  "--write-movie", os.path.join(carpeta, "cuadro.png"), "--quit-after", "240"], log)
    cuadros = sorted(f for f in os.listdir(carpeta) if f.endswith(".png"))
    if not cuadros:
        aviso("No se pudo sacar la portada. Sacala a mano (captura de pantalla 16:9).")
        return None
    png = os.path.join(carpeta, cuadros[-1])
    jpg = os.path.join(carpeta, "portada.jpg")
    script = (
        "Add-Type -AssemblyName System.Drawing;"
        f"$i=[System.Drawing.Image]::FromFile('{png}');"
        "$e=[System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|?{$_.MimeType -eq 'image/jpeg'};"
        "$p=New-Object System.Drawing.Imaging.EncoderParameters 1;"
        "$p.Param[0]=New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality,85L);"
        f"$i.Save('{jpg}',$e,$p);$i.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", script], check=False)
    if not os.path.isfile(jpg):
        shutil.copy(png, jpg.replace(".jpg", ".png"))
        return jpg.replace(".jpg", ".png")
    print(f"  Portada: {jpg}  (revisala: si no te gusta, reemplazala por una captura propia)")
    return jpg


# ------------------------------------------------------------ juegos.json

def es_pendiente(valor):
    return valor in (None, "", []) or (isinstance(valor, str) and re.search(r"ID_DEL_|PEGAR_", valor))


def combinar(existente, nuevo, tecnicos):
    """Lo ya cargado gana, salvo los datos técnicos (hash, tamaños, versión)."""
    resultado = dict(existente)
    for clave, valor in nuevo.items():
        if isinstance(valor, dict):
            resultado[clave] = combinar(existente.get(clave, {}), valor, tecnicos)
        elif clave in tecnicos and not es_pendiente(valor):
            resultado[clave] = valor
        elif es_pendiente(existente.get(clave)):
            resultado[clave] = valor
    return resultado


def agregar_a_galeria(ficha, portada):
    id_juego = ficha["id"]
    if portada:
        destino = os.path.join(GALERIA, "juegos", id_juego)
        os.makedirs(destino, exist_ok=True)
        final = os.path.join(destino, "portada" + os.path.splitext(portada)[1])
        if not os.path.isfile(final):
            shutil.copy(portada, final)
        else:
            print(f"  Ya había una portada en {final}; no la reemplacé.")
        ficha["portada"] = f"juegos/{id_juego}/{os.path.basename(final)}"

    ruta = os.path.join(GALERIA, "data", "juegos.json")
    with open(ruta, encoding="utf-8") as f:
        juegos = json.load(f)
    tecnicos = {"sha256", "sha256_linux", "tamanio", "tamanio_linux", "godot_version"}
    for i, j in enumerate(juegos):
        if j.get("id") == id_juego:
            juegos[i] = combinar(j, ficha, tecnicos)
            accion = "actualizado"
            break
    else:
        juegos.append(ficha)
        accion = "agregado"
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        json.dump(juegos, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"  Juego {accion} en data/juegos.json")


# ------------------------------------------------------------------- main

def main():
    # Que los tildes y emojis se vean bien en la consola de Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Prepara un juego de Godot para la galería del taller.")
    ap.add_argument("proyecto")
    ap.add_argument("--id")
    ap.add_argument("--linux", action="store_true")
    ap.add_argument("--web", action="store_true")
    ap.add_argument("--portada", action="store_true")
    ap.add_argument("--agregar", action="store_true")
    ap.add_argument("--godot", default=GODOT_POR_DEFECTO)
    ap.add_argument("--salida", default=SALIDA_POR_DEFECTO)
    a = ap.parse_args()

    proyecto = os.path.abspath(a.proyecto)
    if not os.path.isfile(a.godot):
        sys.exit(f"No encontré Godot en {a.godot}. Indicá la ruta con --godot.")

    titulo, version_proyecto = leer_project_godot(proyecto)
    id_juego = a.id or a_id(os.path.basename(proyecto))
    config = config_galeria()
    version_taller = config["godot"]["version_corta"]
    version_completa = config["godot"]["version"]

    print(f"Juego: {titulo}   (id: {id_juego})")
    paso("Revisando la versión de Godot")
    print(f"  Proyecto: {version_proyecto or 'desconocida'}   Taller: {version_taller}")
    if version_proyecto and not version_taller.startswith(version_proyecto):
        aviso(f"El proyecto se hizo con Godot {version_proyecto}, no con la {version_taller} del taller.")
        aviso("La ficha va a pedir la versión del taller; revisá que el juego funcione bien.")

    os.makedirs(os.path.join(EXPORTADOS, id_juego), exist_ok=True)
    log = os.path.join(EXPORTADOS, id_juego, "registro.log")
    open(log, "w").close()

    plataformas = ["Windows Desktop"] + (["Linux"] if a.linux else []) + (["Web"] if a.web else [])
    paso("Configuración de exportación")
    asegurar_presets(proyecto, id_juego, plataformas)

    paso("Importando recursos (la primera vez puede tardar varios minutos)")
    correr_godot(a.godot, ["--headless", "--path", proyecto, "--import"], log)

    salida = os.path.join(a.salida, id_juego)
    os.makedirs(salida, exist_ok=True)
    leeme = escribir_leeme(id_juego, titulo)
    ficha = {
        "id": id_juego, "titulo": titulo, "autores": [], "anio": datetime.date.today().year,
        "genero": "", "curso": "", "descripcion": "", "controles": "",
        "portada": "", "capturas": [], "godot_version": version_completa,
        "ejecutable": {"windows": "https://drive.google.com/file/d/ID_DEL_EJECUTABLE/view"},
        "proyecto": {"url": "https://drive.google.com/file/d/ID_DEL_PROYECTO/view"},
    }
    resumen = []

    for nombre in plataformas:
        paso(f"Exportando: {nombre}")
        carpeta, archivo = exportar(a.godot, proyecto, id_juego, nombre, log)
        if nombre == "Windows Desktop":
            z = zip_carpeta(carpeta, os.path.join(salida, f"{id_juego}-windows.zip"), id_juego, extras=[leeme])
            ficha["ejecutable"]["sha256"] = sha256(archivo)
            ficha["ejecutable"]["tamanio"] = tamanio_legible(os.path.getsize(z))
        elif nombre == "Linux":
            z = zip_carpeta(carpeta, os.path.join(salida, f"{id_juego}-linux.zip"), id_juego,
                            extras=[leeme], ejecutables={os.path.basename(archivo)})
            ficha["ejecutable"]["linux"] = "https://drive.google.com/file/d/ID_DEL_EJECUTABLE_LINUX/view"
            ficha["ejecutable"]["sha256_linux"] = sha256(archivo)
            ficha["ejecutable"]["tamanio_linux"] = tamanio_legible(os.path.getsize(z))
        else:  # Web: index.html en la raíz del zip, como pide itch.io
            z = zip_carpeta(carpeta, os.path.join(salida, f"{id_juego}-web.zip"), "")
            peso = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(carpeta) for f in fs)
            ficha["web"] = {"url": "", "tamanio": tamanio_legible(peso)}
            print(f"  Versión web lista en {carpeta}")
        resumen.append((os.path.basename(z), tamanio_legible(os.path.getsize(z))))

    paso("Armando el zip del proyecto (sin la carpeta .godot)")
    z = zip_proyecto(proyecto, os.path.join(salida, f"{id_juego}-proyecto.zip"), id_juego)
    ficha["proyecto"]["tamanio"] = tamanio_legible(os.path.getsize(z))
    resumen.append((os.path.basename(z), ficha["proyecto"]["tamanio"]))

    portada = None
    if a.portada:
        paso("Sacando la portada")
        portada = sacar_portada(a.godot, proyecto, id_juego, log)

    with open(os.path.join(salida, "ficha.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(ficha, f, ensure_ascii=False, indent=2)

    if a.agregar:
        paso("Cargando el juego en la galería")
        agregar_a_galeria(ficha, portada)

    paso("Listo ✅")
    print(f"  Archivos para subir a Drive, en {salida}:")
    for nombre, peso in resumen:
        print(f"    - {nombre}  ({peso})")
    print(f"  SHA-256 (Windows): {ficha['ejecutable']['sha256']}")
    print("\n  Falta: subir los zip a Drive, pegar los links en data/juegos.json y completar")
    print("  autores, descripción, controles y género. Después: git add . / git commit / git push")


if __name__ == "__main__":
    main()
