// ==========================================================
// Ficha de un juego: juego.html?id=<id>
// Busca el juego en data/juegos.json y completa la página.
// ==========================================================

const $ = (id) => document.getElementById(id);

function mostrarError(mensaje) {
  $("estado").textContent = mensaje;
  $("estado").classList.add("estado--error");
}

// Configura un botón de descarga; si el link no está cargado, lo desactiva.
function prepararDescarga(boton, url, textoNormal) {
  if (linkPendiente(url)) {
    boton.removeAttribute("href");
    boton.classList.add("boton--desactivado");
    boton.setAttribute("aria-disabled", "true");
    boton.textContent = "Link todavía no disponible";
  } else {
    boton.href = url;
    boton.textContent = textoNormal;
  }
}

function llenarFicha(juego, config) {
  document.title = juego.titulo + " · Galería del Taller de Godot";

  $("titulo").textContent = juego.titulo;
  $("autores").textContent = juego.autores && juego.autores.length ? "Por " + juego.autores.join(", ") : "";
  llenarEtiquetas($("etiquetas"), juego);
  ponerPortada($("portada"), juego, { diferida: false });

  $("descripcion").textContent = juego.descripcion || "";
  if (juego.controles) {
    $("controles").textContent = juego.controles;
  } else {
    $("seccion-controles").hidden = true;
  }

  // Capturas
  const capturas = juego.capturas || [];
  if (capturas.length) {
    $("seccion-capturas").hidden = false;
    $("capturas").replaceChildren(
      ...capturas.map((ruta, i) => {
        const item = crear("li");
        const enlace = crear("a");
        enlace.href = ruta;
        enlace.target = "_blank";
        const img = document.createElement("img");
        img.src = ruta;
        img.alt = `Captura ${i + 1} de ${juego.titulo}`;
        img.loading = "lazy";
        img.addEventListener("error", () => item.remove());
        enlace.append(img);
        item.append(enlace);
        return item;
      })
    );
  }

  // Jugar en el navegador (si hay versión web publicada)
  const web = juego.web || {};
  if (!linkPendiente(web.url)) {
    $("online").hidden = false;
    $("boton-web").href = web.url;
    $("dato-web").textContent =
      "Necesita teclado y mouse (no anda en celulares)." +
      (web.tamanio ? ` La primera vez descarga ${web.tamanio}, puede tardar.` : "");
  }

  // Jugar
  const ejecutable = juego.ejecutable || {};
  if (!linkPendiente(ejecutable.linux)) {
    $("linux").hidden = false;
    $("boton-linux").href = ejecutable.linux;
    $("tamanio-linux").textContent = ejecutable.tamanio_linux ? `(${ejecutable.tamanio_linux})` : "";
  }
  prepararDescarga($("boton-ejecutable"), ejecutable.windows, "Descargar para Windows");
  $("tamanio-ejecutable").textContent = ejecutable.tamanio ? "Tamaño: " + ejecutable.tamanio + " (.zip)" : "";

  if (ejecutable.sha256 && !linkPendiente(ejecutable.sha256)) {
    $("hash").hidden = false;
    $("hash-valor").textContent = ejecutable.sha256;
    $("copiar-hash").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(ejecutable.sha256);
        $("copiar-hash").textContent = "¡Copiado!";
      } catch {
        $("copiar-hash").textContent = "Seleccionalo y copialo";
      }
      setTimeout(() => ($("copiar-hash").textContent = "Copiar"), 2000);
    });
  }

  // Editar
  const proyecto = juego.proyecto || {};
  prepararDescarga($("boton-proyecto"), proyecto.url, "Descargar proyecto");
  $("tamanio-proyecto").textContent = proyecto.tamanio ? "Tamaño: " + proyecto.tamanio + " (.zip)" : "";

  const versionJuego = juego.godot_version || config.godot.version;
  $("version-requerida").textContent = versionCorta(versionJuego);
  if (versionJuego !== config.godot.version) {
    $("alerta-version").hidden = false;
    $("alerta-version").textContent =
      `Ojo: este juego se hizo con Godot ${versionCorta(versionJuego)}, ` +
      `no con la versión actual del taller (${config.godot.version_corta}). ` +
      `Abrilo con Godot ${versionCorta(versionJuego)}.`;
  }

  $("estado").textContent = "";
  $("ficha").hidden = false;
}

async function iniciar() {
  const id = new URLSearchParams(location.search).get("id");
  if (!id) {
    mostrarError("No se indicó qué juego mostrar. Volvé a la galería y elegí uno.");
    return;
  }

  try {
    const [config, juegos] = await Promise.all([sitio.config, sitio.juegos()]);
    const juego = juegos.find((j) => j.id === id);
    if (!juego) {
      mostrarError(`No encontramos el juego "${id}". Puede que lo hayan sacado o que el link esté mal.`);
      return;
    }
    llenarFicha(juego, config);
  } catch (error) {
    console.error(error);
    mostrarError(mensajeErrorCarga(error));
  }
}

iniciar();
