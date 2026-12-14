# Cómo publicar un juego en la galería

Checklist para el profe. Seguilo en orden cada vez que sumes un juego.

> ⚡ **Atajo:** los pasos 2, 3 y 4 (exportar, armar los zip y calcular el SHA-256) los hace solo el programa `herramientas/preparar_juego.py`. Desde la carpeta de la galería, en PowerShell:
>
> ```powershell
> python herramientas\preparar_juego.py "C:\Users\MiniLab\Documents\Proyectos-alumnos\nombre-del-juego" --portada --agregar
> ```
>
> - Deja los zip en `C:\Godot\ParaDrive\<id>\`, listos para subir a Drive.
> - `--portada` abre el juego 8 segundos y guarda una imagen como portada.
> - `--agregar` carga el juego en `data/juegos.json` (no pisa links ni textos que ya estén).
> - `--linux` y `--web` exportan también para Linux y para el navegador.
> - Si querés un `LEEME.txt` propio, escribilo en `C:\Godot\Exportados\<id>\LEEME.txt` y volvé a correr el programa.
>
> Después solo falta el paso 5 (subir a Drive) y completar en el JSON los links, autores, descripción, controles y género.

## 1. Recibir y probar el proyecto

- [ ] Pedirle al alumno la **carpeta completa** del proyecto (la que tiene `project.godot`).
- [ ] Abrirla con **Godot 4.5.1 Standard** y probar el juego de punta a punta (F5).
- [ ] Revisar que no haya contenido inapropiado ni datos personales (nombres completos, fotos, etc.).
- [ ] Elegir el **id** del juego: en minúsculas, sin tildes ni espacios, con guiones. Ej.: `laberinto-espacial`.

## 2. Exportar el ejecutable

- [ ] En Godot: **Proyecto → Exportar…**
- [ ] Si no está, **Agregar… → Windows Desktop**. (Si pide plantillas de exportación, tocar *Administrar plantillas de exportación → Descargar e instalar*.)
- [ ] En la pestaña **Binary Format**, activar **Embed PCK** → así queda un solo `.exe`.
- [ ] **Exportar proyecto…** → guardarlo como `<id>.exe` en una carpeta **fuera** del proyecto (por ejemplo `C:\Godot\Exportados\<id>\`).
- [ ] Abrir el `.exe` exportado y probar que ande.

## 3. Armar los dos .zip

**Ejecutable** — `<id>-windows.zip`, con:
- `<id>.exe`
- `LEEME.txt` con el nombre del juego, los autores y los controles.

**Proyecto** — `<id>-proyecto.zip`, con la carpeta del proyecto **sin**:
- la carpeta `.godot/` (es caché: Godot la regenera y suele ocupar mucho),
- exportaciones viejas (`.exe`, `.pck`) que hayan quedado adentro,
- archivos que no hacen falta (videos de prueba, copias de seguridad, etc.).

Para crear cada zip: seleccionar los archivos → clic derecho → **Comprimir en archivo ZIP** (en Windows 11: *Comprimir en… → Archivo ZIP*).

> Si el proyecto sigue pesando mucho, revisá texturas enormes (4K/8K que no hacen falta) y audio `.wav` (pasarlo a `.ogg`).

## 4. Revisar el ejecutable y anotar su código SHA-256

- [ ] Escanearlo con el antivirus (clic derecho → *Examinar con Microsoft Defender*). Opcional: subirlo a [VirusTotal](https://www.virustotal.com).
- [ ] Calcular el SHA-256 en PowerShell y copiar el resultado (la columna *Hash*):

```powershell
Get-FileHash .\<id>.exe -Algorithm SHA256
```

## 5. Subir a Google Drive

- [ ] Crear la carpeta `Galería Taller Godot/<id>/` y subir los dos `.zip`.
- [ ] Clic derecho sobre cada archivo → **Compartir** → *Acceso general*: **Cualquier persona con el enlace** → **Lector**.
- [ ] **Copiar enlace** de cada uno (tiene la forma `https://drive.google.com/file/d/…/view`).
- [ ] Pegar cada link en una **ventana de incógnito** y confirmar que se puede descargar sin iniciar sesión.

## 6. Agregar el juego a la web

- [ ] Crear la carpeta `juegos/<id>/` y poner:
  - `portada.jpg` — captura del juego en 16:9 (ideal 1280×720).
  - `captura-1.jpg`, `captura-2.jpg`… — opcionales.
- [ ] Abrir `data/juegos.json` y agregar un bloque copiado de `plantillas/juego-ejemplo.json`. Completar:
  - `id`, `titulo`, `autores` (solo nombre + inicial o apodo), `anio`, `descripcion`, `controles`
  - `genero` (ej. `"Terror"`, `"Aventura"`, `"Plataformas"`) y `curso` (opcional, ej. `"Grupo A"`): sirven para los filtros de la galería. Escribilos siempre igual para que se agrupen bien.
  - `portada` y `capturas` con las rutas del paso anterior
  - `ejecutable.windows` y `proyecto.url` con los links de Drive
  - `ejecutable.sha256` con el código del paso 4
  - `tamanio` de cada zip (ej. `"85 MB"`, `"1,2 GB"`)
- [ ] Ojo con las **comas** entre bloques del JSON: cada `{ … }` va separado por una coma, y el último no lleva coma después.
- [ ] La primera vez que publiques un juego real, **borrá los dos juegos de ejemplo**.

## 7. Probar y publicar

- [ ] Probar localmente: en la carpeta del proyecto ejecutar `python -m http.server 8000` y entrar a <http://localhost:8000>. Revisar la tarjeta y la ficha del juego.
  - Si la galería muestra un error, casi siempre es una coma de más o de menos en `juegos.json`.
- [ ] Publicar:

```powershell
git add .
git commit -m "Agregar juego <titulo>"
git push
```

- [ ] Esperar 1–2 minutos y revisar la web publicada.

## Versión para jugar en el navegador (opcional)

- Exportar con `--web`. Queda la carpeta `C:\Godot\Exportados\<id>\web\` y el zip `<id>-web.zip`.
- **Probarla antes:** en PowerShell, `python -m http.server 8001 --directory C:\Godot\Exportados\<id>\web` y abrir <http://localhost:8001>. Si anda lenta en las compus del taller, mejor no publicarla.
- **Dónde publicarla:**
  - Si ningún archivo de la carpeta `web` pesa más de **100 MB**: copiar la carpeta a `juegos/<id>/web/` de la galería y poner en el JSON `"web": { "url": "juegos/<id>/web/index.html", ... }`.
  - Si algún archivo pesa más (pasa con juegos 3D grandes): subir `<id>-web.zip` a **itch.io** como juego HTML ("This file will be played in the browser") y poner el link de itch.io en `web.url`.
- Con `web.url` cargado, la ficha muestra el botón verde **"▶ Jugar en el navegador"**.

## Actualizar un juego ya publicado

- En Drive: clic derecho sobre el archivo → **Administrar versiones** → **Subir nueva versión**. Así **el link no cambia**.
- Si cambió el `.exe`, recalcular el SHA-256 y actualizarlo en `juegos.json`.

## Sacar un juego

- Borrar su bloque de `data/juegos.json` y la carpeta `juegos/<id>/`, hacer commit y push.
- Si también querés que no se pueda descargar, dejar de compartir (o borrar) los archivos en Drive.
