# panel/views.py
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views import View
from django.views.generic import TemplateView

from noticias.models import Noticia

from .forms import FormularioFiltro
from .mixins import PersonalMixin
from .services import buscar_noticias, pagina_de_noticias, resumen_noticias


class VistaPanelNoticias(PersonalMixin, TemplateView):
    """Página de la lista: tarjetas de resumen y filtros. Las filas llegan por AJAX."""

    template_name = "panel/inicio.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["formulario"] = FormularioFiltro()
        context.update(resumen_noticias())
        return context


class VistaListadoNoticias(PersonalMixin, View):
    """GET por AJAX: devuelve un bloque de filas en HTML y los datos para seguir cargando."""

    def get(self, request, *args, **kwargs):
        formulario = FormularioFiltro(request.GET)
        if not formulario.is_valid():
            primer_error = next(iter(formulario.errors.values()))[0]
            return JsonResponse({"error": primer_error}, status=422)

        datos = formulario.cleaned_data
        pagina = pagina_de_noticias(buscar_noticias(datos), datos["offset"] or 0)
        html = render_to_string("panel/_filas.html", {"noticias": pagina["noticias"]}, request=request)
        return JsonResponse({
            "html": html,
            "total": pagina["total"],
            "siguiente": pagina["siguiente"],
            "hay_mas": pagina["hay_mas"],
        })


class VistaCambiarEstado(PersonalMixin, View):
    """POST por AJAX: publica o pasa a borrador una noticia (interruptor de la lista)."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        noticia = get_object_or_404(Noticia, pk=kwargs["pk"])
        noticia.publicada = not noticia.publicada
        noticia.save(update_fields=["publicada", "actualizada"])
        return JsonResponse({"publicada": noticia.publicada})
