# paginas/views.py
from django.views.generic import RedirectView


class VistaInicio(RedirectView):
    """Temporal: mientras no existe el portal público (paso 4c), la raíz lleva al panel."""

    pattern_name = "panel:inicio"
    permanent = False
