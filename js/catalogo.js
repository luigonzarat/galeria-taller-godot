// ==========================================================
// Catálogo: lee data/juegos.json, arma una tarjeta por juego
// y permite buscar y filtrar por año, género y curso.
// ==========================================================

const grilla = document.getElementById("grilla");
const estado = document.getElementById("estado");
const contador = document.getElementById("contador");
const filtros = document.getElementById("filtros");
const buscar = document.getElementById("buscar");
const limpiar = document.getElementById("limpiar-filtros");

// Filtros desplegables: campo del JSON -> <select>
const SELECTORES = {
  anio: document.getElementById("filtro-anio"),
  genero: document.getElementById("filtro-genero"),
  curso: document.getElementById("filtro-curso"),
};

let todos = [];

function crearTarjeta(juego) {
  const item = crear("li", "tarjeta");

  const enlace = crear("a", "tarjeta__enlace");
  enlace.href = "juego.html?id=" + encodeURIComponent(juego.id);

  // Imagen (o iniciales si no hay portada o no carga)
  const imagen = crear("div", "tarjeta__imagen");
  ponerPortada(imagen, juego);

  // Textos
  const cuerpo = crear("div", "tarjeta__cuerpo");
  cuerpo.append(crear("h3", "tarjeta__titulo", juego.titulo));
  if (juego.autores && juego.autores.length) {
    cuerpo.append(crear("p", "tarjeta__autores", "Por " + juego.autores.join(", ")));
  }

  const etiquetas = crear("div", "tarjeta__etiquetas");
  llenarEtiquetas(etiquetas, juego);
  cuerpo.append(etiquetas);

  enlace.append(imagen, cuerpo);
  item.append(enlace);
  return item;
}

// Quita tildes y pasa a minúsculas: "Lució" -> "lucio"
function normalizar(texto) {
  return String(texto || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
}

// Llena cada <select> con los valores que existen en los juegos.
// Si un campo tiene menos de 2 valores distintos, el filtro no tiene sentido y se oculta.
function prepararSelectores() {
  for (const [campo, select] of Object.entries(SELECTORES)) {
    const valores = [...new Set(todos.map((j) => j[campo]).filter((v) => v !== undefined && v !== ""))];
    valores.sort((a, b) => (campo === "anio" ? b - a : String(a).localeCompare(String(b), "es")));
    for (const valor of valores) {
      const opcion = crear("option", null, String(valor));
      opcion.value = String(valor);
      select.append(opcion);
    }
    select.closest(".filtros__campo").hidden = valores.length < 2;
  }
}

function aplicarFiltros() {
  const texto = normalizar(buscar.value.trim());
  const elegidos = Object.entries(SELECTORES).filter(([, s]) => s.value !== "");

  const visibles = todos.filter((juego) => {
    const textoJuego = normalizar([juego.titulo, ...(juego.autores || []), juego.descripcion, juego.genero].join(" "));
    if (texto && !textoJuego.includes(texto)) return false;
    return elegidos.every(([campo, select]) => String(juego[campo]) === select.value);
  });

  grilla.replaceChildren(...visibles.map(crearTarjeta));

  const hayFiltro = texto !== "" || elegidos.length > 0;
  limpiar.hidden = !hayFiltro;

  const cantidad = (n) => (n === 1 ? "1 juego" : n + " juegos");
  contador.textContent = hayFiltro ? `${visibles.length} de ${cantidad(todos.length)}` : cantidad(todos.length);

  if (!todos.length) estado.textContent = "Todavía no hay juegos publicados.";
  else if (!visibles.length) estado.textContent = "No hay juegos que coincidan con la búsqueda.";
  else estado.textContent = "";
}

async function iniciar() {
  try {
    todos = await sitio.juegos();

    // Más nuevos primero, y dentro del mismo año por título
    todos.sort((a, b) => (b.anio || 0) - (a.anio || 0) || a.titulo.localeCompare(b.titulo, "es"));

    prepararSelectores();
    filtros.hidden = todos.length < 2;

    buscar.addEventListener("input", aplicarFiltros);
    Object.values(SELECTORES).forEach((s) => s.addEventListener("change", aplicarFiltros));
    limpiar.addEventListener("click", () => {
      buscar.value = "";
      Object.values(SELECTORES).forEach((s) => (s.value = ""));
      aplicarFiltros();
      buscar.focus();
    });

    aplicarFiltros();
  } catch (error) {
    console.error(error);
    estado.textContent = mensajeErrorCarga(error);
    estado.classList.add("estado--error");
  }
}

iniciar();
sitio.config.catch((error) => console.error(error));
