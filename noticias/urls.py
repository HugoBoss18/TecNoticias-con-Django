# noticias/urls.py
from django.urls import path

from .views import VistaBuscarNoticias, VistaDetalleNoticia, VistaPortada

app_name = "noticias"

urlpatterns = [
    path("", VistaPortada.as_view(), name="portada"),
    path("buscar/", VistaBuscarNoticias.as_view(), name="buscar"),
    path("noticias/<int:pk>/", VistaDetalleNoticia.as_view(), name="detalle"),
]
