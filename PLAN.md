# Plan del proyecto: Galería de juegos del taller de Godot

## 1. Objetivo

Una página web donde el profe publica los juegos 3D hechos por sus alumnos en Godot. Cada juego tiene:

- **Ejecutable** (para jugar) + tutorial de cómo abrirlo aunque Windows/antivirus avise que es "riesgoso".
- **Proyecto editable** (para abrirlo en Godot) + tutorial de cómo importarlo.
- Un acceso visible a **la versión de Godot que se usa en el taller**.

## 2. Decisiones de arquitectura (recomendadas)

| Tema | Decisión | Por qué |
|---|---|---|
| Tipo de sitio | **Sitio estático** (HTML + CSS + JS, sin servidor ni base de datos) | Gratis, sin mantenimiento, fácil de entender y de mostrar en clase. |
| Hosting de la web | **GitHub Pages** (alternativa: Netlify) | Gratis, se actualiza con un `git push`. |
| Dónde viven los archivos pesados (.zip) | **Google Drive** del profe, una carpeta por juego, compartida como "Cualquier persona con el enlace → Lector" | Los proyectos pesan entre 1 y 1,5 GB y el profe tiene mucho espacio en Drive. GitHub Pages solo admite 100 MB por archivo. Ver detalles en la sección 2.1. |
| Catálogo de juegos | Un archivo **`data/juegos.json`** | Para sumar un juego solo se agrega un bloque al JSON, sin tocar HTML. |
| Versión de Godot | Un archivo **`data/config.json`** | Se cambia en un solo lugar y se actualiza en toda la web. |
| Subida de juegos | **La hace el profe** (no los alumnos directamente) | Así el profe revisa cada juego antes de publicarlo. Se puede automatizar más adelante (fase 6). |

### 2.1 Google Drive para las descargas

**Sí, funciona.** La web solo muestra un botón con el link de Drive, y el archivo se descarga desde Drive. Hay que tener en cuenta lo siguiente:

- **Organización en Drive:**
  ```
  Galería Taller Godot/
  └─ <id-del-juego>/
     ├─ <id>-windows.zip     (ejecutable)
     └─ <id>-proyecto.zip    (proyecto editable)
  ```
- **Permisos:** compartir **cada archivo o la carpeta** como *"Cualquier persona con el enlace" → "Lector"*. Si no, al alumno le va a pedir que inicie sesión o que solicite acceso.
- **Qué link usar:** el normal de "Copiar enlace" (`https://drive.google.com/file/d/ID/view`). No conviene armar un link de descarga directa: con archivos grandes Drive igual muestra una página intermedia.
- **Aviso de Drive con archivos grandes:** con archivos de más de ~100 MB, Drive muestra *"No se puede analizar este archivo en busca de virus"*. Hay que tocar **"Descargar de todas formas"**. Esto va en los dos tutoriales, con captura.
- **Límite de descargas:** si un archivo se descarga muchísimas veces en un día, Drive puede bloquearlo por unas horas (*"Se superó la cuota de descarga"*). Con un taller no debería pasar. Si pasa, se espera 24 h o se sube una copia.
- **No mover ni reemplazar los archivos** sin actualizar el link: si borrás un archivo y lo subís de nuevo, cambia el ID y el link de la web deja de andar. Para actualizar un juego, usá **"Administrar versiones" → "Subir nueva versión"** (clic derecho sobre el archivo). Así el link no cambia.
- **Ejecutables:** también pueden ir a Drive (todo en un mismo lugar, más simple). GitHub Releases sigue siendo una alternativa si en algún momento Drive bloquea un `.exe`.

### 2.2 Reducir el peso de los proyectos

Antes de subir, conviene revisar por qué pesan 1–1,5 GB:

- **Sacar la carpeta `.godot/`**. Es la caché de importación y suele ser una parte grande del peso. Godot la regenera sola al abrir el proyecto.
- Sacar builds viejos (`.exe`, `.pck`) que hayan quedado adentro del proyecto.
- Revisar texturas enormes (4K o 8K que no hacen falta) y audio en `.wav` (pasarlo a `.ogg`).
- Comprimir en `.zip`.

Es probable que muchos proyectos bajen bastante de peso solo con el primer punto.

## 3. Estructura de carpetas

```
Juegos/
├─ index.html                 # Catálogo: grilla de tarjetas con todos los juegos
├─ juego.html                 # Ficha de un juego (juego.html?id=nombre-del-juego)
├─ godot.html                 # Versión de Godot del taller + link de descarga
├─ tutoriales/
│  ├─ ejecutar.html           # Cómo descargar y jugar (SmartScreen, antivirus)
│  └─ abrir-proyecto.html     # Cómo abrir el proyecto en Godot
├─ css/estilos.css
├─ js/
│  ├─ catalogo.js             # Lee juegos.json y arma la grilla
│  └─ ficha.js                # Lee juegos.json y arma la ficha de un juego
├─ data/
│  ├─ config.json             # Versión de Godot, links, nombre del taller
│  └─ juegos.json             # Lista de juegos
├─ juegos/
│  └─ <id-del-juego>/
│     ├─ portada.jpg          # 16:9, ~1280x720
│     └─ captura-1.jpg ...    # Capturas opcionales
├─ img/tutoriales/            # Capturas de pantalla para los tutoriales
├─ plantillas/
│  └─ juego-ejemplo.json      # Bloque para copiar al agregar un juego
└─ docs/
   └─ como-publicar-un-juego.md  # Checklist para el profe
```

## 4. Formato de datos

### `data/config.json`
```json
{
  "taller": "Taller de Videojuegos con Godot",
  "godot": {
    "version": "4.5.1-stable",
    "edicion": "Estándar (GDScript)",
    "descarga": "https://godotengine.org/download/archive/4.5.1-stable/",
    "notas": "Usar exactamente esta versión para abrir los proyectos."
  }
}
```

### `data/juegos.json`
```json
[
  {
    "id": "laberinto-espacial",
    "titulo": "Laberinto Espacial",
    "autores": ["Sofi R.", "Tomi G."],
    "anio": 2026,
    "descripcion": "Escapá del laberinto antes de que se acabe el oxígeno.",
    "controles": "WASD para moverse, Espacio para saltar, Esc para pausar.",
    "portada": "juegos/laberinto-espacial/portada.jpg",
    "capturas": ["juegos/laberinto-espacial/captura-1.jpg"],
    "godot_version": "4.5.1-stable",
    "ejecutable": {
      "windows": "https://drive.google.com/file/d/ID_DEL_EJECUTABLE/view",
      "sha256": "...",
      "tamanio": "85 MB"
    },
    "proyecto": {
      "url": "https://drive.google.com/file/d/ID_DEL_PROYECTO/view",
      "tamanio": "1,2 GB"
    }
  }
]
```

## 5. Fases

### Fase 0 — Preparación (1 clase / 1 tarde)
- [x] Definir la **versión de Godot** del taller: **4.5.1-stable**.
- [x] Edición: **Estándar (GDScript)**, no .NET.
- [ ] Crear cuenta/organización de GitHub para el taller y el repositorio.
- [ ] Crear la carpeta **"Galería Taller Godot"** en Google Drive.
- [ ] `git init` en esta carpeta y primer commit con README y PLAN.
- [ ] Pedir **autorización de las familias** para publicar nombres y juegos (usar nombre + inicial o apodo, nunca datos personales).

### Fase 1 — Esqueleto del sitio
- [x] `index.html` con encabezado, botón fijo "Descargá Godot 4.5.1" y grilla de juegos.
- [x] `css/estilos.css`: diseño responsive y modo oscuro automático (según la configuración de la compu).
- [x] `data/config.json` y `data/juegos.json` con 2 juegos de ejemplo (borrarlos cuando haya juegos reales).
- [x] `js/comun.js`: carga los JSON y completa la versión de Godot en toda la página.
- [x] `js/catalogo.js`: dibuja una tarjeta por juego (portada, título, autores, año). Si no hay portada, muestra las iniciales del juego.
- [x] Probado localmente con `python -m http.server 8000`. Si se abre el HTML con doble clic, la página muestra cómo abrirla bien.

### Fase 2 — Ficha de cada juego
- [x] `juego.html?id=...` con: portada, capturas, descripción, controles, autores.
- [x] Dos bloques claros:
  - **🎮 Jugar** → botón "Descargar para Windows" + aviso de Windows + link a *tutorial de ejecutar*.
  - **🛠️ Editar** → botón "Descargar proyecto" + versión de Godot requerida + link a *tutorial de abrir proyecto*.
- [x] Mostrar el hash SHA-256 del ejecutable (desplegable, con botón "Copiar").
- [x] Si un link de Drive no está cargado (quedó el texto de la plantilla), el botón aparece desactivado: "Link todavía no disponible".
- [x] Si un juego se hizo con otra versión de Godot, la ficha avisa con qué versión abrirlo.
- [x] Mensaje claro si el `id` no existe.

### Fase 3 — Tutoriales
- [x] **`tutoriales/ejecutar.html`**: por qué aparece el aviso (no hay firma digital), descarga desde Drive ("Descargar de todas formas"), aviso del navegador ("Conservar"), extraer el .zip, SmartScreen ("Más información" → "Ejecutar de todas formas"), cómo recuperar el juego si el antivirus lo pone en cuarentena, y problemas frecuentes.
- [x] **`tutoriales/abrir-proyecto.html`**: misma versión de Godot, espacio libre, descarga desde Drive, extraer en ruta corta, Importar → `project.godot`, primera carga lenta, probar con F5, y problemas frecuentes (aviso de conversión de versión: **cancelar**).
- [x] **`godot.html`**: versión 4.5.1 grande, botón a la descarga oficial, aviso Standard vs .NET, cómo dejarlo listo en Windows y preguntas frecuentes.
- [x] El botón de la barra superior y el pie de todas las páginas llevan a `godot.html` y a los tutoriales.
- [~] **Capturas de pantalla** en `img/tutoriales/` (mientras falte una, la página muestra un recuadro "📷 Captura pendiente"):
  - [x] `smartscreen-1.png` — "Windows protegió su PC" con "Más información".
  - [x] `smartscreen-2.png` — el mismo aviso con el botón "Ejecutar de todas formas".
  - [x] `godot-descarga.png` — página de descarga de Godot 4.5.1 con Windows / Standard marcado.
  - [x] `godot-importar.png` — Administrador de proyectos de Godot con el botón "Importar".
  - [ ] `drive-descargar-de-todas-formas.png` — aviso de Drive con archivos grandes. Se saca cuando haya un juego de más de 100 MB subido a Drive.
  - [ ] `extraer-todo.png` — clic derecho sobre un .zip → "Extraer todo…". Sacarla en una compu **sin WinRAR** (en la del taller WinRAR desactiva el extractor de Windows), por ejemplo durante la prueba en otra PC.
- [ ] Probar los tutoriales con un alumno que no los haya visto y corregir lo que no se entienda.

### Fase 4 — Publicación
- [x] Repo publicado en GitHub (`luigonzarat/galeria-taller-godot`) con **GitHub Pages** desde la rama `main`: <https://luigonzarat.github.io/galeria-taller-godot/>
- [x] `docs/como-publicar-un-juego.md`: checklist completo para el profe.
- [ ] Subir los dos `.zip` de un juego real a Drive y probar los links **en una ventana de incógnito** (sin sesión de Google) para confirmar que se pueden descargar.
- [ ] Probar el recorrido completo en una PC "limpia" (ej. la de casa de un alumno).

### Fase 5 — Pulido
- [x] Búsqueda (título, autor, descripción; sin importar tildes) y filtros por año, género y curso. Cada filtro aparece solo cuando hay 2 o más valores distintos; la barra entera aparece cuando hay 2 o más juegos.
- [x] Campos opcionales nuevos en `juegos.json`: `genero` (se muestra como etiqueta destacada) y `curso`.
- [x] Página `sobre.html` ("Sobre el taller"), enlazada desde el pie de todas las páginas. **El texto es un punto de partida: editarlo** (dónde, edades, cómo anotarse…).
- [x] Imagen para compartir en redes (`img/compartir.jpg`, 1200×630) y etiquetas Open Graph en todas las páginas.
- [x] Ícono de pestaña (`img/icono.svg`).
- [x] Accesibilidad: enlace "Saltar al contenido", foco visible con teclado, colores con contraste AA (4.5:1 o más), respeta "reducir movimiento", textos alternativos en imágenes, avisos de búsqueda leídos por lectores de pantalla.

### Fase 6 — Opcional / futuro
- [x] **Programa `herramientas/preparar_juego.py`**: revisa la versión, crea la configuración de exportación, exporta (Windows y opcionalmente Linux y Web), arma los zip (el proyecto sin `.godot`), calcula el SHA-256, saca la portada y carga el juego en `juegos.json` sin pisar lo ya escrito. Probado con *Slender Lucho TT*.
- [x] Godot 4.5.1 y sus plantillas de exportación instalados en esta compu (`C:\Godot\4.5.1`).
- [x] **Builds para Linux**: la ficha muestra "¿Usás Linux? Descargar para Linux" cuando hay link (`ejecutable.linux`).
- [x] **Exportación web**: funciona (sin hilos y con soporte de extensiones, para que ande en GitHub Pages e itch.io). La ficha muestra el botón **"▶ Jugar en el navegador"** cuando hay `web.url`.
  - Prueba con *Slender Lucho TT* en esta compu (Intel HD 530): **Windows ≈ 45 FPS, navegador ≈ 2 FPS** → la versión web de este juego **no es jugable** acá; no publicarla por ahora. Para juegos más livianos sí conviene.
  - Su `index.pck` pesa 112 MB: supera el límite de 100 MB por archivo de GitHub Pages → los juegos grandes van a **itch.io**; los chicos, dentro de la galería (`juegos/<id>/web/`).
- [ ] macOS: se puede exportar desde Windows, pero sin firma de Apple el Mac lo bloquea como "dañado" y hay que usar la Terminal para abrirlo. **No recomendado** por ahora: a quien tenga Mac, mandarlo a abrir el proyecto en Godot.
- [ ] Formulario para que los alumnos envíen sus juegos (Google Form con subida de archivos → el profe revisa y publica).
- [ ] Crear la página del taller en **itch.io** (cuenta del profe) para las versiones web de juegos grandes.

## 6. Checklist para publicar un juego (resumen; detalle en `docs/como-publicar-un-juego.md`)

1. Pedir al alumno el proyecto completo (carpeta con `project.godot`).
2. Abrirlo con la versión de Godot del taller y probarlo.
3. **Exportar ejecutable** (Proyecto → Exportar → Windows Desktop), con **"Embed PCK"** activado para que quede un solo `.exe`.
4. Armar `nombre-juego-windows.zip` (el `.exe` + un `LEEME.txt` con controles).
5. Armar `nombre-juego-proyecto.zip` **sin** la carpeta `.godot/` (se regenera sola) ni builds viejos (ver 2.2).
6. Escanear el ejecutable con el antivirus (opcional: subirlo a VirusTotal) y calcular su SHA-256:
   `Get-FileHash .\juego.exe -Algorithm SHA256`
7. Subir los dos `.zip` a `Galería Taller Godot/<id>/` en Drive, compartir como "Cualquier persona con el enlace → Lector" y copiar los links.
8. Agregar portada/capturas en `juegos/<id>/` y el bloque en `data/juegos.json`.
9. `git commit` + `git push` → la web se actualiza sola en 1–2 minutos.

## 7. Riesgos y cómo los cubrimos

| Riesgo | Mitigación |
|---|---|
| Windows/antivirus bloquea el `.exe` | Tutorial con capturas + explicación + hash + revisión del profe + (futuro) versión web. |
| El proyecto no abre por versión distinta | Versión fija en `config.json`, mostrada en cada ficha con link directo. |
| Archivos muy pesados (1–1,5 GB) | Google Drive; sacar `.godot/` y optimizar texturas/audio antes de subir. |
| Drive pide permiso o iniciar sesión | Compartir como "Cualquier persona con el enlace" y probar siempre en incógnito. |
| Drive bloquea por exceso de descargas | Poco probable en un taller; esperar 24 h o subir una copia. |
| Link roto al actualizar un juego | Usar "Administrar versiones" en Drive en vez de borrar y volver a subir. |
| Datos personales de menores | Solo nombre + inicial o apodo, autorización de las familias, sin fotos de los alumnos. |
| Un alumno sube algo inapropiado | Publicación siempre por el profe, nunca directa. |
