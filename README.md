# 🎮 Galería de juegos del Taller de Godot

🌐 **Web publicada:** <https://luigonzarat.github.io/galeria-taller-godot/>

Página web para publicar los juegos 3D creados por los alumnos del taller de videojuegos con **Godot**.
Cada juego se puede **descargar para jugar** (ejecutable) y **descargar para editar** (proyecto de Godot), con tutoriales paso a paso para ambos casos.

> 📌 **Versión de Godot del taller:** `4.5.1-stable`, edición **Estándar (GDScript)** — [Descargar Godot 4.5.1](https://godotengine.org/download/archive/4.5.1-stable/)
> ⚠️ En la página de descarga elegir **Standard**, no **.NET**.
> *(Si cambia, actualizar `data/config.json` y esta línea.)*

---

## ✨ Qué ofrece la web

- **Catálogo** con todos los juegos (portada, título, autores, año).
- **Ficha de cada juego** con descripción, controles y capturas.
- **🎮 Jugar:** descarga del ejecutable para Windows + tutorial para abrirlo aunque Windows muestre el aviso de "archivo riesgoso".
- **🛠️ Editar:** descarga del proyecto completo + tutorial para abrirlo en Godot.
- **Acceso directo a la versión de Godot** que usamos en el taller.

## 🧱 Cómo está hecho

- Sitio **estático**: HTML + CSS + JavaScript, sin servidor ni base de datos.
- Publicado gratis con **GitHub Pages**.
- Los archivos pesados (`.zip` de cada juego, los proyectos pesan 1–1,5 GB) se suben a **Google Drive**, compartidos como "Cualquier persona con el enlace → Lector". La web solo guarda los links.
- La lista de juegos vive en `data/juegos.json`: para sumar un juego no hace falta tocar HTML.

## 📁 Estructura

```
├─ index.html               Catálogo de juegos
├─ juego.html               Ficha de un juego (juego.html?id=...)
├─ godot.html               Versión de Godot del taller
├─ sobre.html               Sobre el taller (texto para editar)
├─ tutoriales/
│  ├─ ejecutar.html         Cómo jugar (aviso de Windows / antivirus)
│  └─ abrir-proyecto.html   Cómo abrir el proyecto en Godot
├─ css/                     Estilos
├─ js/
│  ├─ comun.js              Carga los datos (compartido por todas las páginas)
│  ├─ catalogo.js           Arma las tarjetas del catálogo
│  └─ ficha.js              Arma la ficha de un juego
├─ data/
│  ├─ config.json           Versión de Godot y datos del taller
│  └─ juegos.json           Lista de juegos
├─ juegos/<id>/             Portada y capturas de cada juego
├─ img/                     Ícono, imagen para compartir y capturas de los tutoriales
├─ plantillas/              Bloque de ejemplo para agregar un juego
├─ herramientas/
│  └─ preparar_juego.py     Exporta un juego y arma los zip automáticamente
├─ docs/                    Guías para el profe
└─ PLAN.md                  Plan de trabajo por fases
```

## 🚀 Ver la web en tu computadora

Los navegadores no dejan leer los `.json` si abrís el HTML con doble clic, así que hace falta un servidor local. Desde esta carpeta:

```powershell
python -m http.server 8000
```

Y abrí <http://localhost:8000>. (Alternativa: extensión **Live Server** de VS Code.)

## ➕ Cómo agregar un juego (resumen)

**La forma rápida** (hace la exportación, los zip, el SHA-256 y la portada):

```powershell
python herramientas\preparar_juego.py "C:\ruta\al\proyecto" --portada --agregar
```

Después subí los zip de `C:\Godot\ParaDrive\<id>\` a Drive y completá los links y los datos en `data/juegos.json`.

**Paso a paso a mano:**

1. Abrir el proyecto del alumno con Godot 4.5.1 y probarlo.
2. Exportar para Windows (**Proyecto → Exportar → Windows Desktop**) con **"Embed PCK"** activado.
3. Armar dos `.zip`:
   - `<id>-windows.zip` → el `.exe` (+ `LEEME.txt` con los controles).
   - `<id>-proyecto.zip` → la carpeta del proyecto **sin** `.godot/` (es caché, Godot la regenera y suele ocupar mucho).
4. Calcular el hash del ejecutable:
   ```powershell
   Get-FileHash .\juego.exe -Algorithm SHA256
   ```
5. Subir los dos `.zip` a `Galería Taller Godot/<id>/` en **Google Drive**, compartir como "Cualquier persona con el enlace → Lector", copiar los links y **probarlos en una ventana de incógnito**.
6. Poner portada y capturas en `juegos/<id>/`.
7. Copiar `plantillas/juego-ejemplo.json` a `data/juegos.json` y completarlo.
8. `git commit` y `git push` → la web se actualiza sola.

Checklist detallado: [`docs/como-publicar-un-juego.md`](docs/como-publicar-un-juego.md).

> 💡 **Para actualizar un juego** ya publicado, en Drive usá clic derecho → **"Administrar versiones" → "Subir nueva versión"**. Si borrás el archivo y lo subís de nuevo, el link cambia y la web deja de encontrarlo.

## ☁️ Avisos de Google Drive

Con archivos de más de ~100 MB, Drive muestra *"Google Drive no puede analizar este archivo en busca de virus"*. Es normal: hay que tocar **"Descargar de todos modos"**. Los tutoriales lo explican con capturas.

## ⚠️ Sobre el aviso de "archivo riesgoso"

Los ejecutables de los alumnos **no están firmados digitalmente** (eso lo hacen las empresas pagando un certificado), por eso Windows SmartScreen o el antivirus pueden avisar al abrirlos. No significa que tengan virus.
Todos los juegos los revisa el profe antes de publicarlos, y cada ficha muestra el **SHA-256** del archivo para poder verificarlo.
El tutorial [`tutoriales/ejecutar.html`](tutoriales/ejecutar.html) explica cómo abrirlos ("Más información" → "Ejecutar de todas formas").

## 🔒 Privacidad de los alumnos

- Publicar solo **nombre + inicial** o un **apodo**.
- Contar con la **autorización de las familias**.
- No incluir fotos, mails ni otros datos personales.

## 🗺️ Estado del proyecto

Ver [`PLAN.md`](PLAN.md) para las fases y tareas.

- [ ] Fase 0 — Preparación
- [x] Fase 1 — Esqueleto del sitio
- [x] Fase 2 — Ficha de cada juego
- [x] Fase 3 — Tutoriales (falta la captura de "Extraer todo", ver PLAN.md)
- [~] Fase 4 — Publicación (web online; falta subir el primer juego real y probar en otra PC)
- [x] Fase 5 — Pulido
- [~] Fase 6 — Extras: automatización, Linux y web listos; faltan itch.io y el formulario

## 📄 Licencia

Código de la web: a definir (sugerido: MIT).
Cada juego pertenece a sus autores; se publica con su permiso y el de sus familias.
