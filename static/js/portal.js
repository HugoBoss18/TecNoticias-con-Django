// static/js/portal.js
// Portal público. AJAX con fetch, sin jQuery.
// - Portada: búsqueda por texto y fechas, y scroll infinito (bloques de 12).
// - Detalle: visor de fotos en un modal de Bootstrap (flechas y botones).
// Los textos se asignan siempre con textContent.
(function () {
  "use strict";

  function mostrar(nodo, visible) {
    nodo.classList.toggle("d-none", !visible);
  }

  // ---------------------------------------------------------------- Portada

  var tarjetas = document.getElementById("tarjetas");
  var formulario = document.getElementById("busqueda");

  if (tarjetas && formulario) {
    var el = {
      conteo: document.getElementById("conteo"),
      cargando: document.getElementById("cargando"),
      vacio: document.getElementById("vacio"),
      fin: document.getElementById("fin"),
      error: document.getElementById("error"),
      centinela: document.getElementById("centinela")
    };
    // El primer bloque ya viene en la página; se sigue desde ahí.
    var estado = {
      offset: parseInt(tarjetas.dataset.siguiente, 10) || 0,
      hayMas: tarjetas.dataset.hayMas === "1",
      cargando: false,
      peticion: 0
    };

    var cargar = function (reiniciar) {
      if (reiniciar) {
        estado.offset = 0;
        estado.hayMas = true;
        estado.cargando = false;
        tarjetas.innerHTML = "";
        mostrar(el.vacio, false);
        mostrar(el.fin, false);
        mostrar(el.error, false);
      }
      if (!estado.hayMas || estado.cargando) {
        return;
      }

      // Cada petición lleva un número: si llega una respuesta vieja (búsqueda anterior), se ignora.
      var miPeticion = ++estado.peticion;
      estado.cargando = true;
      mostrar(el.cargando, true);

      var parametros = new URLSearchParams(new FormData(formulario));
      parametros.set("offset", estado.offset);

      fetch(tarjetas.dataset.url + "?" + parametros.toString(), {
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
            el.error.textContent = resultado.datos.error || "No se pudieron cargar las noticias.";
            mostrar(el.error, true);
            return;
          }
          var datos = resultado.datos;
          tarjetas.insertAdjacentHTML("beforeend", datos.html);
          estado.offset = datos.siguiente;
          estado.hayMas = datos.hay_mas;
          if (reiniciar) {
            el.conteo.textContent = datos.total === 1
              ? "1 noticia encontrada"
              : datos.total + " noticias encontradas";
          }
          mostrar(el.vacio, datos.total === 0);
          mostrar(el.fin, !datos.hay_mas && datos.total > 0);
        })
        .catch(function () {
          if (miPeticion !== estado.peticion) {
            return;
          }
          estado.hayMas = false;
          el.error.textContent = "Error de conexión. Recarga la página e inténtalo de nuevo.";
          mostrar(el.error, true);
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
    };

    new IntersectionObserver(function (entradas) {
      if (entradas[0].isIntersecting) {
        cargar(false);
      }
    }, { rootMargin: "400px" }).observe(el.centinela);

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
        el.conteo.textContent = "";
        cargar(true);
      }, 0);
    });
  }

  // ---------------------------------------------------------------- Visor de fotos

  var visor = document.getElementById("visor-fotos");

  if (visor && window.bootstrap && window.bootstrap.Modal) {
    var imagen = visor.querySelector("[data-visor-imagen]");
    var descripcion = visor.querySelector("[data-visor-descripcion]");
    var posicion = visor.querySelector("[data-visor-posicion]");
    var anterior = visor.querySelector("[data-visor-anterior]");
    var siguiente = visor.querySelector("[data-visor-siguiente]");
    var fotos = [];
    var actual = 0;

    var verFoto = function (indice) {
      if (indice < 0 || indice >= fotos.length) {
        return;
      }
      actual = indice;
      var enlace = fotos[indice];
      var texto = enlace.getAttribute("data-visor-descripcion") || "";
      imagen.src = enlace.href;
      imagen.alt = texto || "Foto de la noticia";
      descripcion.textContent = texto;
      posicion.textContent = (indice + 1) + " de " + fotos.length;
      anterior.disabled = indice === 0;
      siguiente.disabled = indice === fotos.length - 1;
      anterior.hidden = siguiente.hidden = fotos.length < 2;
    };

    document.addEventListener("click", function (evento) {
      var enlace = evento.target.closest("a[data-visor-foto]");
      // Con Ctrl, Cmd, Mayús o botón central se respeta abrir en otra pestaña.
      if (!enlace || evento.button !== 0 || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) {
        return;
      }
      evento.preventDefault();
      var grupo = enlace.closest("[data-visor-grupo]") || document;
      fotos = Array.prototype.slice.call(grupo.querySelectorAll("a[data-visor-foto]"));
      verFoto(fotos.indexOf(enlace));
      bootstrap.Modal.getOrCreateInstance(visor).show();
    });

    anterior.addEventListener("click", function () {
      verFoto(actual - 1);
    });

    siguiente.addEventListener("click", function () {
      verFoto(actual + 1);
    });

    visor.addEventListener("keydown", function (evento) {
      if (evento.key === "ArrowLeft") {
        evento.preventDefault();
        verFoto(actual - 1);
      } else if (evento.key === "ArrowRight") {
        evento.preventDefault();
        verFoto(actual + 1);
      }
    });

    visor.addEventListener("hidden.bs.modal", function () {
      // Deja de descargar la foto y devuelve el foco a la imagen que lo abrió.
      imagen.removeAttribute("src");
      var origen = fotos[actual];
      fotos = [];
      if (origen) {
        origen.focus();
      }
    });
  }
})();
