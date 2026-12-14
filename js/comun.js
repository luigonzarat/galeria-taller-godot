// ==========================================================
// Código compartido por todas las páginas.
// - Carga data/config.json y data/juegos.json
// - Completa los elementos con data-config="..." y data-godot-link
// ==========================================================

// La ruta base cambia si la página está dentro de una subcarpeta (ej. tutoriales/).
const RAIZ = document.currentScript.src.replace(/js\/comun\.js.*$/, "");

async function cargarJSON(ruta) {
  const respuesta = await fetch(RAIZ + ruta, { cache: "no-cache" });
  if (!respuesta.ok) {
    throw new Error(`No se pudo cargar ${ruta} (error ${respuesta.status})`);
  }
  return respuesta.json();
}

// Lee un valor anidado: leerValor(config, "godot.version") -> "4.5.1-stable"
function leerValor(objeto, ruta) {
  return ruta.split(".").reduce((valor, clave) => (valor == null ? valor : valor[clave]), objeto);
}

function aplicarConfig(config) {
  document.querySelectorAll("[data-config]").forEach((el) => {
    const valor = leerValor(config, el.dataset.config);
    if (valor != null) el.textContent = valor;
  });
  document.querySelectorAll("[data-godot-link]").forEach((el) => {
    if (config.godot && config.godot.descarga) el.href = config.godot.descarga;
  });
}

// Mensaje de ayuda cuando la página se abre con doble clic (file://)
function mensajeErrorCarga(error) {
  if (location.protocol === "file:") {
    return "La página se abrió con doble clic y así el navegador no deja leer los datos. " +
      "Abrila con un servidor local: en esta carpeta ejecutá  python -m http.server 8000  " +
      "y entrá a http://localhost:8000";
  }
  return "No se pudieron cargar los datos de la galería. " + error.message;
}

// ---------- Ayudas para armar HTML (usadas por catálogo y ficha) ----------

// Crea un elemento con clase y texto (textContent evita inyectar HTML).
function crear(etiqueta, clase, texto) {
  const el = document.createElement(etiqueta);
  if (clase) el.className = clase;
  if (texto != null) el.textContent = texto;
  return el;
}

// "Laberinto Espacial" -> "LE"
function iniciales(titulo) {
  return titulo
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((palabra) => palabra[0].toUpperCase())
    .join("");
}

// Pone la portada del juego en el contenedor, o sus iniciales si no hay o no carga.
function ponerPortada(contenedor, juego, { diferida = true } = {}) {
  const relleno = () =>
    contenedor.replaceChildren(crear("span", "tarjeta__iniciales", iniciales(juego.titulo)));
  if (!juego.portada) return relleno();
  const img = document.createElement("img");
  img.src = juego.portada;
  img.alt = "Portada de " + juego.titulo;
  if (diferida) img.loading = "lazy";
  img.addEventListener("error", relleno);
  contenedor.replaceChildren(img);
}

// "4.5.1-stable" -> "4.5.1"
function versionCorta(version) {
  return (version || "").replace("-stable", "");
}

function llenarEtiquetas(contenedor, juego) {
  if (juego.genero) contenedor.append(crear("span", "etiqueta etiqueta--genero", juego.genero));
  if (juego.anio) contenedor.append(crear("span", "etiqueta", String(juego.anio)));
  if (juego.curso) contenedor.append(crear("span", "etiqueta", juego.curso));
  if (juego.godot_version) {
    contenedor.append(crear("span", "etiqueta", "Godot " + versionCorta(juego.godot_version)));
  }
}

// Un link está "pendiente" si quedó vacío o con el texto de la plantilla.
function linkPendiente(url) {
  return !url || /ID_DEL_|PEGAR_/.test(url);
}

// Capturas de los tutoriales: si la imagen todavía no existe, muestra un recuadro
// indicando qué archivo hay que agregar en img/tutoriales/.
function prepararCapturasTutorial() {
  document.querySelectorAll(".captura-tutorial img").forEach((img) => {
    const reemplazar = () => {
      const caja = crear("div", "captura-pendiente");
      caja.append("📷 Captura pendiente: ", crear("code", null, img.getAttribute("src")));
      img.replaceWith(caja);
    };
    if (img.complete && img.naturalWidth === 0) reemplazar();
    else img.addEventListener("error", reemplazar);
  });
}
prepararCapturasTutorial();

const sitio = {
  config: cargarJSON("data/config.json").then((config) => {
    aplicarConfig(config);
    return config;
  }),
  juegos: () => cargarJSON("data/juegos.json"),
};
