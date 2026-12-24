# noticias/templatetags/noticias_extras.py
from django import template
from django.utils.safestring import mark_safe

from noticias.limpieza import limpiar_html

register = template.Library()


@register.filter
def limpiar(html):
    """Muestra el HTML de una noticia ya limpio (por si se editó desde el admin de Django)."""
    return mark_safe(limpiar_html(html))
