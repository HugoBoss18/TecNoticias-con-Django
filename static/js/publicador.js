// static/js/publicador.js
// Publicador de una sola pantalla (plantillas/panel/formulario.html). AJAX con fetch, sin jQuery.
// - TinyMCE local para el cuerpo de la noticia.
// - Imágenes nuevas en memoria del navegador: solo se suben al publicar, en un solo envío.
//   Si se cancela, no queda nada guardado en el servidor.
// - «Vista previa» valida los textos en el servidor y muestra la noticia como se verá.
// Los textos se asignan siempre con textContent; el único HTML que se inserta es el
// contenido que devuelve el servidor ya limpio (nh3).
(function () {
  "use strict";

  var raiz = document.getElementById("publicador");
  if (!raiz) {
    return;
  }

  var formulario = document.getElementById("formulario-noticia");
  var galeria = document.getElementById("galeria");
  var entrada = document.getElementById("entrada-imagenes");
  var zona = document.getElementById("zona-imagenes");
  var botonVerMas = document.getElementById("ver-mas");
  var conteoImagenes = document.getElementById("conteo-imagenes");
  var plantillaFoto = document.getElementById("plantilla-foto");
  var maxImagenes = parseInt(raiz.dataset.maxImagenes, 10) || 20;
  var VISIBLES = 4;
  var MAX_BYTES = 10 * 1024 * 1024;
  var TIPOS = ["image/jpeg", "image/png", "image/webp", "image/gif"];

  var nuevas = [];      // { archivo, url, nodo }
  var eliminar = [];    // ids de fotos guardadas que se quitaron
  var sucio = false;    // hay cambios sin guardar
  var saliendo = false; // el usuario confirmó salir (Cancelar, Eliminar o Publicar)

  function leerCsrf() {
    var campo = formulario.querySelector("[name=csrfmiddlewaretoken]");
    return campo ? campo.value : "";
  }

  function marcarCambios() {
    sucio = true;
  }

  // ---------------------------------------------------------------- TinyMCE

  var oscuro = document.documentElement.getAttribute("data-bs-theme") === "dark";
  var baseTinymce = raiz.dataset.tinymce;

  tinymce.init({
    selector: "#id_contenido",
    base_url: baseTinymce,
    suffix: ".min",
    license_key: "gpl",
    language: "es_MX",
    language_url: baseTinymce + "/langs/es_MX.js",
    skin: oscuro ? "oxide-dark" : "oxide",
    content_css: oscuro ? "dark" : "default",
    menubar: false,
    branding: false,
    promotion: false,
    plugins: "lists link autolink table wordcount autoresize code",
    toolbar: "undo redo | blocks | bold italic underline | bullist numlist | link table | removeformat | code",
    block_formats: "Párrafo=p; Subtítulo=h2; Subtítulo menor=h3",
    min_height: 380,
    autoresize_bottom_margin: 20,
    link_default_target: "_blank",
    setup: function (editor) {
      editor.on("input change undo redo", marcarCambios);
    }
  });

  function contenidoEditor() {
    var editor = tinymce.get("id_contenido");
    if (editor) {
      editor.save(); // copia el HTML del editor al textarea
    }
  }

  // ---------------------------------------------------------------- Contadores

  document.querySelectorAll("[data-contador]").forEach(function (contador) {
    var campo = document.getElementById(contador.dataset.contador);
    if (!campo) {
      return;
    }
    var limite = campo.getAttribute("maxlength");
    var actualizar = function () {
      contador.textContent = campo.value.length + (limite ? " / " + limite : "");
    };
    campo.addEventListener("input", actualizar);
    actualizar();
  });

  formulario.addEventListener("input", marcarCambios);
  formulario.addEventListener("change", marcarCambios);

  // ---------------------------------------------------------------- Imágenes

  function fotosEnGaleria() {
    return Array.prototype.slice.call(galeria.querySelectorAll(".foto-item"));
  }

  function actualizarGaleria() {
    var total = fotosEnGaleria().length;
    conteoImagenes.textContent = total + " / " + maxImagenes;
    document.getElementById("ayuda-portada").hidden = total === 0;
    var ocultas = total - VISIBLES;
    if (ocultas > 0) {
      botonVerMas.hidden = false;
      botonVerMas.textContent = galeria.classList.contains("expandida")
        ? "Ver menos"
        : "Ver " + ocultas + (ocultas === 1 ? " imagen más" : " imágenes más");
    } else {
      botonVerMas.hidden = true;
      galeria.classList.remove("expandida");
    }
  }

  function agregarArchivos(lista) {
    var errores = [];
    var archivos = Array.prototype.slice.call(lista);
    archivos.forEach(function (archivo) {
      if (TIPOS.indexOf(archivo.type) < 0) {
        errores.push("«" + archivo.name + "»: solo se aceptan JPG, PNG, WEBP o GIF.");
        return;
      }
      if (archivo.size > MAX_BYTES) {
        errores.push("«" + archivo.name + "» pesa más de 10 MB.");
        return;
      }
      if (fotosEnGaleria().length >= maxImagenes) {
        errores.push("Una noticia puede tener como máximo " + maxImagenes + " imágenes.");
        return;
      }
      var nodo = plantillaFoto.content.firstElementChild.cloneNode(true);
      var url = URL.createObjectURL(archivo);
      var imagen = nodo.querySelector("img");
      imagen.src = url;
      imagen.alt = "";
      nodo.classList.add("es-nueva");
      galeria.appendChild(nodo);
      nuevas.push({ archivo: archivo, url: url, nodo: nodo });
    });
    // Mensajes repetidos (por ejemplo, el del máximo) se muestran una sola vez.
    mostrarError("imagenes", errores.filter(function (m, i) { return errores.indexOf(m) === i; }));
    if (archivos.length) {
      marcarCambios();
    }
    actualizarGaleria();
  }

  entrada.addEventListener("change", function () {
    agregarArchivos(entrada.files);
    entrada.value = ""; // permite volver a elegir el mismo archivo
  });

  ["dragenter", "dragover"].forEach(function (tipo) {
    zona.addEventListener(tipo, function (evento) {
      evento.preventDefault();
      zona.classList.add("arrastrando");
    });
  });
  ["dragleave", "drop"].forEach(function (tipo) {
    zona.addEventListener(tipo, function (evento) {
      evento.preventDefault();
      zona.classList.remove("arrastrando");
    });
  });
  zona.addEventListener("drop", function (evento) {
    agregarArchivos(evento.dataTransfer.files);
  });

  galeria.addEventListener("click", function (evento) {
    var boton = evento.target.closest(".foto-quitar");
    if (!boton) {
      return;
    }
    var nodo = boton.closest(".foto-item");
    if (nodo.dataset.id) {
      eliminar.push(nodo.dataset.id);
    } else {
      nuevas = nuevas.filter(function (nueva) {
        if (nueva.nodo === nodo) {
          URL.revokeObjectURL(nueva.url);
          return false;
        }
        return true;
      });
    }
    nodo.remove();
    marcarCambios();
    actualizarGaleria();
  });

  botonVerMas.addEventListener("click", function () {
    galeria.classList.toggle("expandida");
    actualizarGaleria();
  });

  actualizarGaleria();

  // ---------------------------------------------------------------- Errores

  function mostrarError(campo, mensajes) {
    var lugar = raiz.querySelector('[data-error="' + campo + '"]');
    if (!lugar) {
      return;
    }
    lugar.textContent = (mensajes || []).join(" ");
    var control = formulario.querySelector('[name="' + campo + '"]');
    if (control) {
      control.classList.toggle("is-invalid", Boolean(mensajes && mensajes.length));
    }
  }

  function limpiarErrores() {
    raiz.querySelectorAll("[data-error]").forEach(function (lugar) {
      lugar.textContent = "";
    });
    formulario.querySelectorAll(".is-invalid").forEach(function (control) {
      control.classList.remove("is-invalid");
    });
  }

  function mostrarErrores(errores) {
    limpiarErrores();
    var primero = null;
    Object.keys(errores).forEach(function (campo) {
      mostrarError(campo, errores[campo]);
      var lugar = raiz.querySelector('[data-error="' + campo + '"]');
      if (!primero && lugar) {
        primero = lugar;
      }
      if (!lugar && errores[campo].length) {
        // Error sin lugar propio (por ejemplo, __all__): se muestra junto a las imágenes.
        mostrarError("imagenes", errores[campo]);
      }
    });
    cambiarModo("edicion");
    if (primero) {
      primero.closest(".caja").scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  // ---------------------------------------------------------------- Modos

  function cambiarModo(modo) {
    document.getElementById("modo-edicion").hidden = modo !== "edicion";
    document.getElementById("modo-vista-previa").hidden = modo !== "vista-previa";
    raiz.querySelectorAll("[data-modo]").forEach(function (barra) {
      barra.hidden = barra.dataset.modo !== modo;
    });
  }

  function ocupado(boton, si) {
    boton.disabled = si;
    if (si) {
      boton.dataset.texto = boton.innerHTML;
      boton.innerHTML = '<span class="spinner-border spinner-border-sm" aria-hidden="true"></span> Un momento…';
    } else if (boton.dataset.texto) {
      boton.innerHTML = boton.dataset.texto;
    }
  }

  function enviar(url, datos) {
    return fetch(url, {
      method: "POST",
      body: datos,
      headers: { "X-CSRFToken": leerCsrf(), "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin"
    }).then(function (respuesta) {
      return respuesta.json().then(function (cuerpo) {
        return { ok: respuesta.ok, estado: respuesta.status, datos: cuerpo };
      }, function () {
        return { ok: false, estado: respuesta.status, datos: {} };
      });
    });
  }

  // ---------------------------------------------------------------- Vista previa

  function texto(id, valor) {
    document.getElementById(id).textContent = valor;
  }

  function armarVistaPrevia(datos) {
    texto("vp-titulo", datos.titulo);
    texto("vp-fecha", datos.fecha);
    texto("vp-introduccion", datos.introduccion);
    document.getElementById("vp-introduccion").hidden = !datos.introduccion;
    var categoria = document.getElementById("vp-categoria");
    categoria.textContent = datos.categoria;
    categoria.hidden = !datos.categoria;
    // Contenido ya limpio por el servidor (noticias/limpieza.py).
    document.getElementById("vp-contenido").innerHTML = datos.contenido;

    // Imágenes en el orden de la galería: la primera es la portada.
    var fotos = fotosEnGaleria().map(function (nodo) {
      var imagen = nodo.querySelector("img");
      return { src: imagen ? imagen.src : "", pie: nodo.querySelector(".foto-pie").value.trim() };
    });
    var portada = document.getElementById("vp-portada");
    var primera = fotos.shift();
    portada.hidden = !primera;
    if (primera) {
      var imagenPortada = portada.querySelector("img");
      imagenPortada.hidden = !primera.src;
      imagenPortada.src = primera.src;
      imagenPortada.alt = primera.pie;
      portada.querySelector("figcaption").textContent = primera.pie;
    }
    var contenedor = document.getElementById("vp-galeria");
    contenedor.textContent = "";
    fotos.forEach(function (foto) {
      var figura = document.createElement("figure");
      if (foto.src) {
        var imagen = document.createElement("img");
        imagen.src = foto.src;
        imagen.alt = foto.pie;
        figura.appendChild(imagen);
      }
      var pie = document.createElement("figcaption");
      pie.textContent = foto.pie;
      figura.appendChild(pie);
      contenedor.appendChild(figura);
    });
    document.getElementById("vp-galeria-seccion").hidden = fotos.length === 0;

    // Créditos
    var creditos = document.getElementById("vp-creditos");
    creditos.textContent = "";
    [["edicion", "Edición"], ["redaccion", "Redacción"], ["fotografia", "Fotografía"], ["webmaster", "Webmaster"]]
      .forEach(function (par) {
        var valor = formulario.querySelector('[name="' + par[0] + '"]').value.trim();
        if (!valor) {
          return;
        }
        var termino = document.createElement("dt");
        termino.textContent = par[1];
        var definicion = document.createElement("dd");
        definicion.textContent = valor;
        creditos.appendChild(termino);
        creditos.appendChild(definicion);
      });
  }

  var botonVistaPrevia = document.getElementById("btn-vista-previa");
  botonVistaPrevia.addEventListener("click", function () {
    contenidoEditor();
    limpiarErrores();
    ocupado(botonVistaPrevia, true);
    enviar(raiz.dataset.urlPrevisualizar, new FormData(formulario))
      .then(function (resultado) {
        if (!resultado.ok) {
          mostrarErrores(resultado.datos.errores || { imagenes: ["No se pudo generar la vista previa."] });
          return;
        }
        armarVistaPrevia(resultado.datos);
        cambiarModo("vista-previa");
        window.scrollTo({ top: 0, behavior: "smooth" });
      })
      .catch(function () {
        mostrarError("imagenes", ["Error de conexión. Inténtalo de nuevo."]);
      })
      .finally(function () {
        ocupado(botonVistaPrevia, false);
      });
  });

  document.getElementById("btn-volver").addEventListener("click", function () {
    cambiarModo("edicion");
  });

  // ---------------------------------------------------------------- Publicar / guardar

  var botonPublicar = document.getElementById("btn-publicar");
  var estadoGuardado = document.getElementById("estado-guardado");

  botonPublicar.addEventListener("click", function () {
    contenidoEditor();
    var datos = new FormData(formulario);
    nuevas.forEach(function (nueva) {
      datos.append("imagenes", nueva.archivo, nueva.archivo.name);
      datos.append("pies", nueva.nodo.querySelector(".foto-pie").value);
    });
    eliminar.forEach(function (id) {
      datos.append("eliminar", id);
    });

    ocupado(botonPublicar, true);
    document.getElementById("btn-volver").disabled = true;
    estadoGuardado.textContent = nuevas.length ? "Subiendo imágenes…" : "Guardando…";

    enviar(raiz.dataset.urlGuardar, datos)
      .then(function (resultado) {
        if (resultado.ok && resultado.datos.redireccion) {
          saliendo = true;
          window.location.href = resultado.datos.redireccion;
          return;
        }
        estadoGuardado.textContent = "";
        if (resultado.estado === 413) {
          mostrarErrores({ imagenes: ["Las imágenes pesan demasiado en total. Quita algunas e inténtalo de nuevo."] });
        } else {
          mostrarErrores(resultado.datos.errores || { imagenes: ["No se pudo guardar. Inténtalo de nuevo."] });
        }
      })
      .catch(function () {
        estadoGuardado.textContent = "Error de conexión. Inténtalo de nuevo.";
      })
      .finally(function () {
        if (!saliendo) {
          ocupado(botonPublicar, false);
          document.getElementById("btn-volver").disabled = false;
        }
      });
  });

  // ---------------------------------------------------------------- Datos de redacción predeterminados

  var botonCreditos = document.getElementById("guardar-creditos");
  var estadoCreditos = document.getElementById("estado-creditos");

  botonCreditos.addEventListener("click", function () {
    var datos = new FormData();
    ["edicion", "redaccion", "fotografia", "webmaster"].forEach(function (campo) {
      datos.append(campo, formulario.querySelector('[name="' + campo + '"]').value);
    });
    botonCreditos.disabled = true;
    estadoCreditos.className = "small";
    estadoCreditos.textContent = "Guardando…";
    enviar(raiz.dataset.urlCreditos, datos)
      .then(function (resultado) {
        estadoCreditos.className = resultado.ok ? "small text-success" : "small text-danger";
        estadoCreditos.textContent = resultado.ok ? "Guardados" : (resultado.datos.error || "No se pudieron guardar.");
      })
      .catch(function () {
        estadoCreditos.className = "small text-danger";
        estadoCreditos.textContent = "Error de conexión.";
      })
      .finally(function () {
        botonCreditos.disabled = false;
      });
  });

  // ---------------------------------------------------------------- Salir sin guardar

  // Cancelar pide confirmación solo si hay cambios (el modal es el de interfaz.js).
  var formCancelar = document.getElementById("form-cancelar");
  formCancelar.addEventListener("submit", function () {
    if (sucio && !formCancelar.dataset.confirmado) {
      formCancelar.setAttribute("data-confirmar-titulo", "Descartar cambios");
      formCancelar.setAttribute("data-confirmar-mensaje", "Tienes cambios sin guardar. ¿Quieres salir y descartarlos?");
      formCancelar.setAttribute("data-confirmar-boton", "Descartar");
      formCancelar.setAttribute("data-confirmar-peligro", "");
    }
  }, true);

  // Si el envío de un formulario que sale de la página no se canceló (por el modal), ya no se avisa.
  document.querySelectorAll(".sale-de-pagina").forEach(function (form) {
    form.addEventListener("submit", function (evento) {
      setTimeout(function () {
        if (!evento.defaultPrevented) {
          saliendo = true;
        }
      }, 0);
    });
  });

  window.addEventListener("beforeunload", function (evento) {
    if (sucio && !saliendo) {
      evento.preventDefault();
      evento.returnValue = "";
    }
  });

  window.addEventListener("pagehide", function () {
    nuevas.forEach(function (nueva) {
      URL.revokeObjectURL(nueva.url);
    });
  });
})();
