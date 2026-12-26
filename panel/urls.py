# panel/urls.py
from django.urls import path

from .views import (
    VistaAcercaDePanel, VistaCambiarEstado, VistaEditarCategoria, VistaEliminarCategoria, VistaEliminarNoticia,
    VistaGuardarCreditos, VistaGuardarNoticia, VistaListaCategorias, VistaListadoNoticias, VistaNuevaCategoria,
    VistaPanelNoticias, VistaPrevisualizar, VistaPublicador,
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
    # Categorías (solo administradores)
    path("categorias/", VistaListaCategorias.as_view(), name="lista_categorias"),
    path("categorias/nueva/", VistaNuevaCategoria.as_view(), name="nueva_categoria"),
    path("categorias/<int:pk>/editar/", VistaEditarCategoria.as_view(), name="editar_categoria"),
    path("categorias/<int:pk>/eliminar/", VistaEliminarCategoria.as_view(), name="eliminar_categoria"),
]
