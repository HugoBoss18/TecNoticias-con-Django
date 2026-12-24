# panel/urls.py
from django.urls import path

from .views import VistaCambiarEstado, VistaListadoNoticias, VistaPanelNoticias

app_name = "panel"

urlpatterns = [
    path("", VistaPanelNoticias.as_view(), name="inicio"),
    path("noticias/", VistaListadoNoticias.as_view(), name="listado"),
    path("noticias/<int:pk>/estado/", VistaCambiarEstado.as_view(), name="estado"),
]
