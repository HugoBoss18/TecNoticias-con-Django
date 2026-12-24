# paginas/urls.py
# Páginas sueltas del sitio. La portada vive en noticias/urls.py.
from django.urls import path

from .views import VistaAcercaDe

app_name = "paginas"

urlpatterns = [
    path("acerca/", VistaAcercaDe.as_view(), name="acerca"),
]
