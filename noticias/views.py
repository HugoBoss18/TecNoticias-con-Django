# noticias/views.py
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views import View
from django.views.generic import DetailView, TemplateView

from .forms import FormularioBusqueda
from .services import bloque_de_noticias, buscar_publicadas, publicadas, sumar_lectura, vecinas


class VistaPortada(TemplateView):
    """Portada del portal: buscador y el primer bloque de noticias (el resto llega por AJAX)."""

    template_name = "noticias/portada.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        bloque = bloque_de_noticias(publicadas(), 0)
        context.update(bloque)
        context["formulario"] = FormularioBusqueda()
        context["destacar"] = True  # la más reciente sale en grande
        return context


class VistaBuscarNoticias(View):
    """GET por AJAX: un bloque de tarjetas en HTML y los datos para seguir cargando."""

    def get(self, request, *args, **kwargs):
        formulario = FormularioBusqueda(request.GET)
        if not formulario.is_valid():
            primer_error = next(iter(formulario.errors.values()))[0]
            return JsonResponse({"error": primer_error}, status=422)

        offset = formulario.cleaned_data["offset"] or 0
        bloque = bloque_de_noticias(buscar_publicadas(formulario.cleaned_data), offset)
        html = render_to_string("noticias/_tarjetas.html", {
            "noticias": bloque["noticias"],
            # Sin filtros, la primera noticia del primer bloque vuelve a salir destacada.
            "destacar": offset == 0 and not formulario.hay_filtros(),
        }, request=request)
        return JsonResponse({
            "html": html,
            "total": bloque["total"],
            "siguiente": bloque["siguiente"],
            "hay_mas": bloque["hay_mas"],
        })


class VistaDetalleNoticia(DetailView):
    """Página de una noticia. Los borradores no existen para el público (404)."""

    template_name = "noticias/detalle.html"
    context_object_name = "noticia"

    def get_object(self, queryset=None):
        noticia = get_object_or_404(publicadas(), pk=self.kwargs["pk"])
        sumar_lectura(noticia)
        return noticia

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        fotos = list(self.object.fotos.all())
        context["portada"] = fotos[0] if fotos else None
        context["galeria"] = fotos[1:]
        context["anterior"], context["siguiente"] = vecinas(self.object)
        usuario = self.request.user
        context["puede_editar"] = usuario.is_authenticated and usuario.is_staff and usuario.puede_editar(self.object)
        return context
