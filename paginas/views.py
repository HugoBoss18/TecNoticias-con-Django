# paginas/views.py
# Páginas sueltas del sitio. La portada vive en la app noticias.
from django.views.generic import TemplateView


class VistaAcercaDe(TemplateView):
    """«Acerca de» en el portal público (la versión del panel está en panel/views.py)."""

    template_name = "paginas/acerca_de.html"
