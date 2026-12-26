# panel/forms.py
from django import forms
from django.utils.html import strip_tags
from django.utils.text import slugify

from noticias.models import Categoria, Noticia

MAX_IMAGENES = 20
MAX_MB_IMAGEN = 10
TIPOS_IMAGEN = ["image/jpeg", "image/png", "image/webp", "image/gif"]


class FormularioFiltro(forms.Form):
    """Filtros de la lista de noticias. Lo envía panel.js por AJAX (GET)."""

    ESTADOS = [("", "Todas"), ("1", "Publicadas"), ("0", "Borradores")]

    texto = forms.CharField(
        label="Buscar", required=False, max_length=100,
        widget=forms.TextInput(attrs={
            "type": "search", "class": "form-control",
            "placeholder": "Título, introducción o número",
        }),
    )
    desde = forms.DateField(
        label="Desde", required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    hasta = forms.DateField(
        label="Hasta", required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    estado = forms.ChoiceField(
        label="Estado", choices=ESTADOS, required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    offset = forms.IntegerField(required=False, min_value=0, widget=forms.HiddenInput)

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and hasta < desde:
            raise forms.ValidationError("La fecha final no puede ser anterior a la inicial.")
        return datos


class FormularioNoticia(forms.ModelForm):
    """Campos de texto del publicador. Las imágenes se validan aparte (validar_imagenes)."""

    class Meta:
        model = Noticia
        fields = [
            "titulo", "fecha", "categoria", "introduccion", "contenido",
            "edicion", "redaccion", "fotografia", "webmaster",
        ]
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "form-control form-control-lg", "maxlength": 200,
                                             "placeholder": "Escribe el título de la noticia"}),
            "fecha": forms.DateInput(attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d"),
            "categoria": forms.Select(attrs={"class": "form-select"}),
            "introduccion": forms.Textarea(attrs={"class": "form-control", "rows": 3, "maxlength": 600,
                                                  "placeholder": "Uno o dos enunciados que resuman la noticia"}),
            "contenido": forms.Textarea(attrs={"class": "form-control", "rows": 14}),
            "edicion": forms.TextInput(attrs={"class": "form-control"}),
            "redaccion": forms.TextInput(attrs={"class": "form-control"}),
            "fotografia": forms.TextInput(attrs={"class": "form-control"}),
            "webmaster": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha"].required = True
        self.fields["categoria"].empty_label = "Sin categoría"

    def clean_titulo(self):
        return self.cleaned_data["titulo"].strip()

    def clean_contenido(self):
        contenido = self.cleaned_data.get("contenido", "")
        if not strip_tags(contenido).replace("&nbsp;", "").strip():
            raise forms.ValidationError("Escribe el contenido de la noticia.")
        return contenido


class FormularioCreditos(forms.Form):
    """Datos de redacción predeterminados del usuario (botón «Guardar como predeterminados»)."""

    edicion = forms.CharField(max_length=100, required=False)
    redaccion = forms.CharField(max_length=100, required=False)
    fotografia = forms.CharField(max_length=100, required=False)
    webmaster = forms.CharField(max_length=100, required=False)


class FormularioCategoria(forms.ModelForm):
    """Alta y edición de una categoría (solo administradores). Sin slug, se genera con el nombre."""

    class Meta:
        model = Categoria
        fields = ["nombre", "slug"]
        labels = {"nombre": "Nombre", "slug": "Slug"}
        help_texts = {
            "slug": "Nombre corto, sin espacios ni acentos. Si lo dejas vacío, se genera con el nombre.",
        }
        error_messages = {
            "nombre": {
                "required": "Escribe el nombre de la categoría.",
                "unique": "Ya existe una categoría con ese nombre.",
            },
            "slug": {
                "invalid": "Usa solo letras sin acento, números, guiones y guiones bajos.",
                "unique": "Ya existe una categoría con ese slug. Escribe otro.",
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False

    def clean_slug(self):
        # El slug generado también pasa por la validación de repetidos del modelo.
        nombre = self.cleaned_data.get("nombre", "")
        slug = self.cleaned_data["slug"] or slugify(nombre)
        if nombre and not slug:
            raise forms.ValidationError("No se pudo generar el slug con ese nombre. Escríbelo tú.")
        return slug


def validar_imagenes(archivos, ya_guardadas=0):
    """Revisa cantidad, tamaño y tipo real (con Pillow) de las imágenes nuevas.

    Devuelve una lista de mensajes de error; vacía si todo está bien.
    """
    errores = []
    if ya_guardadas + len(archivos) > MAX_IMAGENES:
        errores.append(f"Una noticia puede tener como máximo {MAX_IMAGENES} imágenes.")
    campo = forms.ImageField()
    for archivo in archivos:
        if archivo.size > MAX_MB_IMAGEN * 1024 * 1024:
            errores.append(f"«{archivo.name}» pesa más de {MAX_MB_IMAGEN} MB.")
            continue
        try:
            campo.clean(archivo)
        except forms.ValidationError:
            errores.append(f"«{archivo.name}» no es una imagen válida.")
            continue
        if getattr(archivo, "content_type", "") not in TIPOS_IMAGEN:
            errores.append(f"«{archivo.name}»: solo se aceptan JPG, PNG, WEBP o GIF.")
    return errores
