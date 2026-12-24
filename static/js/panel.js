// static/js/panel.js
// Lista de noticias del panel por AJAX (fetch, sin jQuery): filtros, scroll infinito
// y el interruptor para publicar o pasar a borrador. Solo se carga en panel/inicio.html.
// Los textos se asignan siempre con textContent.
(function () {
  "use strict";

  var lista = document.getElementById("lista");
  var formulario = document.getElementById("filtros");
  if (!lista || !formulario) {
    return;
  }

  var el = {
    conteo: document.getElementById("conteo"),
    cargando: document.getElementById("cargando"),
    vacio: document.getElementById("vacio"),
    fin: document.getElementById("fin"),
    error: document.getElementById("error"),
    centinela: document.getElementById("centinela")
  };
  var estado = { offset: 0, hayMas: true, cargando: false, peticion: 0 };

  function mostrar(nodo, visible) {
    nodo.classList.toggle("d-none", !visible);
  }

  function leerCsrf() {
    var coincidencia = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return coincidencia ? decodeURIComponent(coincidencia[1]) : "";
  }

  function mostrarError(texto) {
    el.error.textContent = texto;
    mostrar(el.error, true);
  }

  // ---------------------------------------------------------------- Cargar filas

  function cargar(reiniciar) {
    if (reiniciar) {
      estado.offset = 0;
      estado.hayMas = true;
      estado.cargando = false;
      lista.innerHTML = "";
      mostrar(el.vacio, false);
      mostrar(el.fin, false);
      mostrar(el.error, false);
    }
    if (!estado.hayMas || estado.cargando) {
      return;
    }

    // Cada petición lleva un número: si llega una respuesta vieja (filtro anterior), se ignora.
    var miPeticion = ++estado.peticion;
    estado.cargando = true;
    mostrar(el.cargando, true);

    var parametros = new URLSearchParams(new FormData(formulario));
    parametros.set("offset", estado.offset);

    fetch(lista.dataset.url + "?" + parametros.toString(), {
      headers: { "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin"
    })
      .then(function (respuesta) {
        return respuesta.json().then(function (datos) {
          return { ok: respuesta.ok, datos: datos };
        });
      })
      .then(function (resultado) {
        if (miPeticion !== estado.peticion) {
          return;
        }
        if (!resultado.ok) {
          estado.hayMas = false;
          el.conteo.textContent = "";
          mostrarError(resultado.datos.error || "No se pudieron cargar las noticias.");
          return;
        }
        var datos = resultado.datos;
        lista.insertAdjacentHTML("beforeend", datos.html);
        estado.offset = datos.siguiente;
        estado.hayMas = datos.hay_mas;
        el.conteo.textContent = datos.total === 1
          ? "1 noticia encontrada"
          : datos.total + " noticias encontradas";
        mostrar(el.vacio, datos.total === 0);
        mostrar(el.fin, !datos.hay_mas && datos.total > 0);
      })
      .catch(function () {
        if (miPeticion !== estado.peticion) {
          return;
        }
        estado.hayMas = false;
        mostrarError("Error de conexión. Recarga la página e inténtalo de nuevo.");
      })
      .finally(function () {
        if (miPeticion !== estado.peticion) {
          return;
        }
        estado.cargando = false;
        mostrar(el.cargando, false);
        // Pantallas altas: si el centinela sigue a la vista, carga otro bloque.
        if (estado.hayMas && el.centinela.getBoundingClientRect().top < window.innerHeight) {
          cargar(false);
        }
      });
  }

  new IntersectionObserver(function (entradas) {
    if (entradas[0].isIntersecting) {
      cargar(false);
    }
  }, { rootMargin: "300px" }).observe(el.centinela);

  // ---------------------------------------------------------------- Filtros

  var espera;
  formulario.addEventListener("input", function (evento) {
    if (evento.target.name !== "texto") {
      return;
    }
    clearTimeout(espera);
    espera = setTimeout(function () {
      cargar(true);
    }, 350);
  });

  formulario.addEventListener("change", function (evento) {
    if (evento.target.name !== "texto") {
      cargar(true);
    }
  });

  formulario.addEventListener("submit", function (evento) {
    evento.preventDefault();
    cargar(true);
  });

  formulario.addEventListener("reset", function () {
    // El navegador limpia los campos después del evento: se espera un ciclo.
    setTimeout(function () {
      cargar(true);
    }, 0);
  });

  // ---------------------------------------------------------------- Publicar / borrador

  lista.addEventListener("change", function (evento) {
    var interruptor = evento.target.closest(".interruptor-estado");
    if (!interruptor) {
      return;
    }
    var fila = interruptor.closest(".fila-noticia");
    var etiqueta = fila.querySelector(".etiqueta-estado");
    interruptor.disabled = true;
    mostrar(el.error, false);

    fetch(interruptor.dataset.url, {
      method: "POST",
      headers: { "X-CSRFToken": leerCsrf(), "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin"
    })
      .then(function (respuesta) {
        if (!respuesta.ok) {
          throw new Error("estado " + respuesta.status);
        }
        return respuesta.json();
      })
      .then(function (datos) {
        interruptor.checked = datos.publicada;
        fila.classList.toggle("es-borrador", !datos.publicada);
        etiqueta.textContent = datos.publicada ? "Publicada" : "Borrador";
      })
      .catch(function () {
        interruptor.checked = !interruptor.checked; // regresa al estado anterior
        mostrarError("No se pudo cambiar el estado de la noticia. Inténtalo de nuevo.");
      })
      .finally(function () {
        interruptor.disabled = false;
      });
  });

  cargar(true);
})();
