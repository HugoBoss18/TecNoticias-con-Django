// static/js/base.js
// Año actual en el pie de página (el login no tiene pie).
var anio = document.getElementById("anio");
if (anio) {
  anio.textContent = new Date().getFullYear();
}
