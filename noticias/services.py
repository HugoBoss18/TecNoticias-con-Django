# noticias/services.py
from django.db.models import F, Q

from .models import Noticia

POR_PAGINA = 12


def publicadas():
    """Solo las noticias publicadas, con su categoría y fotos ya cargadas."""
    return Noticia.objects.publicadas().select_related("categoria").prefetch_related("fotos")


def buscar_publicadas(datos):
    """Aplica los filtros ya validados (FormularioBusqueda.cleaned_data)."""
    queryset = publicadas()
    texto = (datos.get("texto") or "").strip()
    if texto:
        queryset = queryset.filter(Q(titulo__icontains=texto) | Q(introduccion__icontains=texto))
    if datos.get("desde"):
        queryset = queryset.filter(fecha__gte=datos["desde"])
    if datos.get("hasta"):
        queryset = queryset.filter(fecha__lte=datos["hasta"])
    return queryset


def bloque_de_noticias(queryset, offset):
    """Un bloque de POR_PAGINA noticias a partir de offset, para el scroll infinito."""
    total = queryset.count()
    noticias = list(queryset[offset:offset + POR_PAGINA])
    siguiente = offset + len(noticias)
    return {"noticias": noticias, "total": total, "siguiente": siguiente, "hay_mas": siguiente < total}


def vecinas(noticia):
    """La noticia publicada anterior (más vieja) y la siguiente (más nueva), con el mismo orden del portal."""
    if not noticia.fecha:
        return None, None
    base = Noticia.objects.publicadas().exclude(fecha__isnull=True).only("id", "titulo", "fecha")
    anterior = base.filter(
        Q(fecha__lt=noticia.fecha) | Q(fecha=noticia.fecha, id__lt=noticia.id)
    ).order_by("-fecha", "-id").first()
    siguiente = base.filter(
        Q(fecha__gt=noticia.fecha) | Q(fecha=noticia.fecha, id__gt=noticia.id)
    ).order_by("fecha", "id").first()
    return anterior, siguiente


def sumar_lectura(noticia):
    """Suma una lectura sin tocar la fecha de última edición (update no ejecuta auto_now)."""
    Noticia.objects.filter(pk=noticia.pk).update(leida=F("leida") + 1)
