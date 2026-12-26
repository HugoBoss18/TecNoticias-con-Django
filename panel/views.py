# panel/views.py
import datetime

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, ListView, TemplateView, UpdateView

from noticias.limpieza import limpiar_html
from noticias.models import Categoria, Noticia

from .forms import (
    FormularioCategoria, FormularioCreditos, FormularioFiltro, FormularioNoticia, MAX_IMAGENES, validar_imagenes,
)
from .mixins import AdministradorMixin, PersonalMixin, noticia_editable
from .services import (
    buscar_noticias, eliminar_noticia, guardar_noticia, pagina_de_noticias, resumen_noticias,
)


def errores_json(formulario, extra=None):
    """Errores de un formulario como {campo: [mensajes]} para el JavaScript del publicador."""
    errores = {campo: list(lista) for campo, lista in formulario.errors.items()}
    if extra:
        errores.setdefault("imagenes", []).extend(extra)
    return JsonResponse({"errores": errores}, status=422)


# ---------------------------------------------------------------- Lista de noticias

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
        for noticia in pagina["noticias"]:
            noticia.editable = request.user.puede_editar(noticia)
        html = render_to_string("panel/_filas.html", {"noticias": pagina["noticias"]}, request=request)
        return JsonResponse({
            "html": html,
            "total": pagina["total"],
            "siguiente": pagina["siguiente"],
            "hay_mas": pagina["hay_mas"],
        })


class VistaCambiarEstado(PersonalMixin, View):
    """POST por AJAX: publica o pasa a borrador una noticia (interruptor de la lista).

    El redactor solo puede cambiar las suyas (403 si no).
    """

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        noticia = noticia_editable(request.user, get_object_or_404(Noticia, pk=kwargs["pk"]))
        noticia.publicada = not noticia.publicada
        noticia.save(update_fields=["publicada", "actualizada"])
        return JsonResponse({"publicada": noticia.publicada})


# ---------------------------------------------------------------- Publicador

class VistaPublicador(PersonalMixin, TemplateView):
    """Pantalla única del publicador (nueva o edición). Guardar y vista previa van por AJAX."""

    template_name = "panel/formulario.html"

    def get_noticia(self):
        if "pk" in self.kwargs:
            noticia = get_object_or_404(Noticia.objects.prefetch_related("fotos"), pk=self.kwargs["pk"])
            return noticia_editable(self.request.user, noticia)
        return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        noticia = self.get_noticia()
        if noticia:
            formulario = FormularioNoticia(instance=noticia)
            url_guardar = reverse("panel:guardar_edicion", args=[noticia.pk])
        else:
            iniciales = {"fecha": timezone.localdate()}
            iniciales.update(self.request.user.creditos_predeterminados())
            formulario = FormularioNoticia(initial=iniciales)
            url_guardar = reverse("panel:guardar_nueva")
        context.update({
            "noticia": noticia,
            "formulario": formulario,
            "fotos": list(noticia.fotos.all()) if noticia else [],
            "url_guardar": url_guardar,
            "max_imagenes": MAX_IMAGENES,
        })
        return context


class VistaPrevisualizar(PersonalMixin, View):
    """POST por AJAX: valida los campos de texto y devuelve el contenido ya limpio para la vista previa.

    No guarda nada ni recibe imágenes: las imágenes nuevas se muestran desde el navegador.
    """

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        formulario = FormularioNoticia(request.POST)
        if not formulario.is_valid():
            return errores_json(formulario)
        datos = formulario.cleaned_data
        fecha = datos["fecha"]
        return JsonResponse({
            "titulo": datos["titulo"],
            "fecha": fecha.strftime("%d/%m/%Y") if isinstance(fecha, datetime.date) else "",
            "categoria": str(datos["categoria"]) if datos["categoria"] else "",
            "introduccion": datos["introduccion"],
            "contenido": limpiar_html(datos["contenido"]),
        })


class VistaGuardarNoticia(PersonalMixin, View):
    """POST por AJAX (multipart): guarda la noticia con sus imágenes en un solo paso."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        noticia = None
        if "pk" in kwargs:
            noticia = noticia_editable(request.user, get_object_or_404(Noticia, pk=kwargs["pk"]))
        formulario = FormularioNoticia(request.POST, instance=noticia)

        archivos = request.FILES.getlist("imagenes")
        pies_nuevos = request.POST.getlist("pies")
        eliminar_ids = [int(i) for i in request.POST.getlist("eliminar") if i.isdigit()]
        pies_existentes = {
            int(clave.removeprefix("pie_")): valor
            for clave, valor in request.POST.items()
            if clave.startswith("pie_") and clave.removeprefix("pie_").isdigit()
        }
        conservadas = noticia.fotos.exclude(pk__in=eliminar_ids).count() if noticia else 0

        errores_imagenes = validar_imagenes(archivos, ya_guardadas=conservadas)
        if len(pies_nuevos) != len(archivos):
            errores_imagenes.append("Las imágenes y sus pies no coinciden. Recarga la página.")
        if not formulario.is_valid() or errores_imagenes:
            return errores_json(formulario, errores_imagenes)

        noticia = guardar_noticia(
            formulario, request.user, archivos, pies_nuevos, pies_existentes, eliminar_ids,
            publicar=noticia is None,
        )
        if "pk" in kwargs:
            messages.success(request, f"Guardamos los cambios de «{noticia.titulo}».")
        else:
            messages.success(request, f"Publicamos «{noticia.titulo}».")
        return JsonResponse({"redireccion": reverse("panel:inicio")})


class VistaEliminarNoticia(PersonalMixin, View):
    """POST (formulario con confirmación): borra la noticia, sus fotos y los archivos."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        noticia = noticia_editable(request.user, get_object_or_404(Noticia, pk=kwargs["pk"]))
        titulo = noticia.titulo
        eliminar_noticia(noticia)
        messages.success(request, f"Eliminamos «{titulo}».")
        return redirect("panel:inicio")


class VistaAcercaDePanel(PersonalMixin, TemplateView):
    """«Acerca de» dentro del panel, con el menú lateral (como en el sistema original)."""

    template_name = "panel/acerca.html"


class VistaGuardarCreditos(PersonalMixin, View):
    """POST por AJAX: guarda los datos de redacción como predeterminados del usuario."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        formulario = FormularioCreditos(request.POST)
        if not formulario.is_valid():
            return JsonResponse({"error": "Revisa los datos de redacción."}, status=422)
        usuario = request.user
        for campo, valor in formulario.cleaned_data.items():
            setattr(usuario, f"credito_{campo}", valor.strip())
        usuario.save(update_fields=[f"credito_{campo}" for campo in formulario.cleaned_data])
        return JsonResponse({"ok": True})


# ---------------------------------------------------------------- Categorías (solo administradores)

class VistaListaCategorias(AdministradorMixin, ListView):
    """Categorías con el número de noticias que usa cada una (en la misma consulta)."""

    queryset = Categoria.objects.annotate(total_noticias=Count("noticias")).order_by("nombre")
    context_object_name = "categorias"
    template_name = "panel/lista_categorias.html"


class VistaNuevaCategoria(AdministradorMixin, SuccessMessageMixin, CreateView):
    model = Categoria
    form_class = FormularioCategoria
    template_name = "panel/formulario_categoria.html"
    success_url = reverse_lazy("panel:lista_categorias")
    success_message = "Creamos la categoría «%(nombre)s»."


class VistaEditarCategoria(AdministradorMixin, SuccessMessageMixin, UpdateView):
    model = Categoria
    form_class = FormularioCategoria
    template_name = "panel/formulario_categoria.html"
    context_object_name = "categoria"
    success_url = reverse_lazy("panel:lista_categorias")
    success_message = "Guardamos los cambios de «%(nombre)s»."


class VistaEliminarCategoria(AdministradorMixin, View):
    """POST (formulario con confirmación): borra la categoría. Sus noticias quedan sin categoría."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        categoria = get_object_or_404(Categoria, pk=kwargs["pk"])
        nombre = categoria.nombre
        categoria.delete()
        messages.success(request, f"Eliminamos la categoría «{nombre}».")
        return redirect("panel:lista_categorias")
