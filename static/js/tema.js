// static/js/tema.js
// Tema claro, oscuro o automático con el soporte nativo de Bootstrap 5.3
// (data-bs-theme en <html>). Se carga sin defer en el <head> para aplicar el tema
// antes de pintar la página y evitar el parpadeo del tema claro.
(function () {
  "use strict";

  var CLAVE = "tecnoticias-tema";
  var PREFERENCIAS = ["light", "dark", "auto"];
  var consultaOscuro = window.matchMedia
    ? window.matchMedia("(prefers-color-scheme: dark)")
    : null;

  function leerGuardada() {
    try {
      var valor = window.localStorage.getItem(CLAVE);
      return PREFERENCIAS.indexOf(valor) >= 0 ? valor : "auto";
    } catch (error) {
      return "auto";
    }
  }

  function guardar(valor) {
    try {
      window.localStorage.setItem(CLAVE, valor);
    } catch (error) {
      // Sin almacenamiento (modo privado, cuota llena): el tema solo dura esta página.
    }
  }

  var preferencia = leerGuardada();

  function temaEfectivo(valor) {
    if (valor === "auto") {
      return consultaOscuro && consultaOscuro.matches ? "dark" : "light";
    }
    return valor;
  }

  function aplicar() {
    document.documentElement.setAttribute("data-bs-theme", temaEfectivo(preferencia));
  }

  function marcarActiva() {
    var opciones = document.querySelectorAll("[data-tema-valor]");
    for (var i = 0; i < opciones.length; i++) {
      var activa = opciones[i].getAttribute("data-tema-valor") === preferencia;
      opciones[i].classList.toggle("active", activa);
      opciones[i].setAttribute("aria-pressed", activa ? "true" : "false");
    }
  }

  function elegir(valor) {
    if (PREFERENCIAS.indexOf(valor) < 0) {
      return;
    }
    preferencia = valor;
    guardar(valor);
    aplicar();
    marcarActiva();
  }

  aplicar();

  // Hay JavaScript: el menú del panel puede ser offcanvas (ver .sin-js en base.css).
  document.documentElement.classList.remove("sin-js");

  // En «Automático» sigue los cambios de la preferencia del sistema.
  if (consultaOscuro) {
    var alCambiarSistema = function () {
      if (preferencia === "auto") {
        aplicar();
      }
    };
    if (consultaOscuro.addEventListener) {
      consultaOscuro.addEventListener("change", alCambiarSistema);
    } else if (consultaOscuro.addListener) {
      consultaOscuro.addListener(alCambiarSistema);
    }
  }

  // Otra pestaña cambió el tema: se sincroniza esta.
  window.addEventListener("storage", function (evento) {
    if (evento.key === CLAVE) {
      preferencia = leerGuardada();
      aplicar();
      marcarActiva();
    }
  });

  document.addEventListener("DOMContentLoaded", function () {
    marcarActiva();
    document.addEventListener("click", function (evento) {
      var opcion = evento.target.closest("[data-tema-valor]");
      if (opcion) {
        elegir(opcion.getAttribute("data-tema-valor"));
      }
    });
  });
})();
