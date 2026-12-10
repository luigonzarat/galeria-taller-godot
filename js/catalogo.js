// ==========================================================
// Catálogo: lee data/juegos.json y arma una tarjeta por juego.
// ==========================================================

const grilla = document.getElementById("grilla");
const estado = document.getElementById("estado");
const contador = document.getElementById("contador");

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

async function iniciar() {
  try {
    const juegos = await sitio.juegos();

    // Más nuevos primero, y dentro del mismo año por título
    juegos.sort((a, b) => (b.anio || 0) - (a.anio || 0) || a.titulo.localeCompare(b.titulo, "es"));

    grilla.replaceChildren(...juegos.map(crearTarjeta));
    contador.textContent = juegos.length === 1 ? "1 juego" : juegos.length + " juegos";
    estado.textContent = juegos.length ? "" : "Todavía no hay juegos publicados.";
  } catch (error) {
    console.error(error);
    estado.textContent = mensajeErrorCarga(error);
    estado.classList.add("estado--error");
  }
}

iniciar();
sitio.config.catch((error) => console.error(error));
