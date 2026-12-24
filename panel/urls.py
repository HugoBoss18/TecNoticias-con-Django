# panel/urls.py
from django.urls import path

from .views import (
    VistaAcercaDePanel, VistaCambiarEstado, VistaEliminarNoticia, VistaGuardarCreditos, VistaGuardarNoticia,
    VistaListadoNoticias, VistaPanelNoticias, VistaPrevisualizar, VistaPublicador,
)

app_name = "panel"

urlpatterns = [
    path("", VistaPanelNoticias.as_view(), name="inicio"),
    path("noticias/", VistaListadoNoticias.as_view(), name="listado"),
    path("noticias/<int:pk>/estado/", VistaCambiarEstado.as_view(), name="estado"),
    # Publicador
    path("noticias/nueva/", VistaPublicador.as_view(), name="nueva"),
    path("noticias/nueva/guardar/", VistaGuardarNoticia.as_view(), name="guardar_nueva"),
    path("noticias/<int:pk>/editar/", VistaPublicador.as_view(), name="editar"),
    path("noticias/<int:pk>/guardar/", VistaGuardarNoticia.as_view(), name="guardar_edicion"),
    path("noticias/<int:pk>/eliminar/", VistaEliminarNoticia.as_view(), name="eliminar"),
    path("noticias/previsualizar/", VistaPrevisualizar.as_view(), name="previsualizar"),
    path("creditos/", VistaGuardarCreditos.as_view(), name="creditos"),
    path("acerca/", VistaAcercaDePanel.as_view(), name="acerca"),
]
