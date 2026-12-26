// static/js/interfaz.js
// Confirmaciones con el modal de Bootstrap y cierre del menú del panel. Se carga al
// final de _base.html, después de bootstrap.bundle. Si este archivo
// o Bootstrap no cargan, los formularios se envían sin confirmar; sin Bootstrap, además,
// el menú del panel se muestra fijo.
// Los textos se asignan siempre con textContent.
(function () {
  "use strict";

  if (!window.bootstrap || !window.bootstrap.Modal) {
    // Sin Bootstrap no hay offcanvas: el menú del panel vuelve a mostrarse fijo.
    document.documentElement.classList.add("sin-js");
    return;
  }

  // ---------------------------------------------------------------- Confirmación

  var modalConfirmacion = document.getElementById("modal-confirmacion");

  if (modalConfirmacion) {
    var titulo = document.getElementById("modal-confirmacion-titulo");
    var mensaje = document.getElementById("modal-confirmacion-mensaje");
    var botonAceptar = modalConfirmacion.querySelector("[data-confirmar-aceptar]");
    var botonCancelar = modalConfirmacion.querySelector("[data-confirmar-cancelar]");
    var pendiente = null; // { formulario, emisor }

    // El emisor (botón pulsado) manda sobre el formulario: así un mismo formulario
    // puede pedir confirmaciones distintas según el botón.
    var origenConfirmacion = function (formulario, emisor) {
      if (emisor && emisor.hasAttribute("data-confirmar-mensaje")) {
        return emisor;
      }
      if (formulario.hasAttribute("data-confirmar-mensaje")) {
        return formulario;
      }
      return null;
    };

    document.addEventListener("submit", function (evento) {
      var formulario = evento.target;
      if (!(formulario instanceof HTMLFormElement)) {
        return;
      }
      if (formulario.dataset.confirmado === "si") {
        // Reenvío después de confirmar: pasa una sola vez.
        delete formulario.dataset.confirmado;
        return;
      }
      var emisor = evento.submitter || null;
      var origen = origenConfirmacion(formulario, emisor);
      if (!origen) {
        return;
      }
      evento.preventDefault();

      var peligro = origen.hasAttribute("data-confirmar-peligro");
      titulo.textContent = origen.getAttribute("data-confirmar-titulo") || "Confirmar";
      mensaje.textContent = origen.getAttribute("data-confirmar-mensaje");
      botonAceptar.textContent = origen.getAttribute("data-confirmar-boton") || "Confirmar";
      botonAceptar.classList.toggle("btn-danger", peligro);
      botonAceptar.classList.toggle("btn-primary", !peligro);
      botonAceptar.disabled = false;
      pendiente = { formulario: formulario, emisor: emisor, peligro: peligro };
      bootstrap.Modal.getOrCreateInstance(modalConfirmacion).show();
    });

    // Foco al abrir: en las acciones de peligro, en «Cancelar» (Enter no destruye nada).
    modalConfirmacion.addEventListener("shown.bs.modal", function () {
      if (pendiente && pendiente.peligro) {
        botonCancelar.focus();
      } else {
        botonAceptar.focus();
      }
    });

    modalConfirmacion.addEventListener("hidden.bs.modal", function () {
      // Al cancelar, el foco vuelve al botón que pidió la confirmación.
      if (pendiente && pendiente.emisor && !botonAceptar.disabled) {
        pendiente.emisor.focus();
      }
      pendiente = null;
    });

    botonAceptar.addEventListener("click", function () {
      if (!pendiente || botonAceptar.disabled) {
        return;
      }
      botonAceptar.disabled = true; // evita el doble envío
      var formulario = pendiente.formulario;
      var emisor = pendiente.emisor;
      formulario.dataset.confirmado = "si";
      if (typeof formulario.requestSubmit === "function") {
        // requestSubmit(emisor) conserva el name y value del botón pulsado
        if (emisor && emisor.form === formulario) {
          formulario.requestSubmit(emisor);
        } else {
          formulario.requestSubmit();
        }
      } else {
        // Navegadores sin requestSubmit: se copia el valor del botón a mano.
        if (emisor && emisor.name) {
          var oculto = document.createElement("input");
          oculto.type = "hidden";
          oculto.name = emisor.name;
          oculto.value = emisor.value;
          formulario.appendChild(oculto);
        }
        formulario.submit();
      }
      // Si el reenvío no llegó a disparar «submit», no se queda marcado.
      delete formulario.dataset.confirmado;
    });

    // Al volver con «Atrás» (caché del navegador) el modal no debe quedar abierto.
    window.addEventListener("pageshow", function (evento) {
      if (evento.persisted) {
        bootstrap.Modal.getOrCreateInstance(modalConfirmacion).hide();
        botonAceptar.disabled = false;
      }
    });
  }

  // --- Menú del panel (offcanvas-lg debajo de lg) -----------------------------
  // Bootstrap ya lo cierra con Esc y con el botón de cerrar. Aquí se cierra también al elegir
  // un enlace: data-bs-dismiss en un <a> cancelaría la navegación, por eso va en JS.
  var menuPanel = document.getElementById("menu-panel");

  if (menuPanel && window.bootstrap.Offcanvas) {
    menuPanel.addEventListener("click", function (evento) {
      var enlace = evento.target.closest("a[href]");
      if (enlace && menuPanel.classList.contains("show")) {
        bootstrap.Offcanvas.getOrCreateInstance(menuPanel).hide();
      }
    });

    // Al volver con «Atrás» la página puede salir de la caché con el menú abierto.
    window.addEventListener("pageshow", function (evento) {
      if (evento.persisted && menuPanel.classList.contains("show")) {
        bootstrap.Offcanvas.getOrCreateInstance(menuPanel).hide();
      }
    });
  }
})();
