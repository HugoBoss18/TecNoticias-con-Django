# panel/services.py
from django.db.models import Q

from noticias.models import Noticia

POR_PAGINA = 15


def resumen_noticias():
    """Totales para las tarjetas de arriba del panel."""
    noticias = Noticia.objects
    return {
        "total": noticias.count(),
        "publicadas": noticias.filter(publicada=True).count(),
        "borradores": noticias.filter(publicada=False).count(),
    }


def buscar_noticias(datos):
    """Aplica los filtros ya validados (FormularioFiltro.cleaned_data) y devuelve el queryset."""
    queryset = Noticia.objects.select_related("categoria").prefetch_related("fotos")

    texto = (datos.get("texto") or "").strip()
    if texto:
        condicion = Q(titulo__icontains=texto) | Q(introduccion__icontains=texto)
        if texto.isdigit():
            condicion |= Q(id=int(texto))
        queryset = queryset.filter(condicion)
    if datos.get("desde"):
        queryset = queryset.filter(fecha__gte=datos["desde"])
    if datos.get("hasta"):
        queryset = queryset.filter(fecha__lte=datos["hasta"])
    if datos.get("estado") in ("0", "1"):
        queryset = queryset.filter(publicada=datos["estado"] == "1")
    return queryset


def pagina_de_noticias(queryset, offset):
    """Un bloque de POR_PAGINA noticias a partir de offset, para el scroll infinito."""
    total = queryset.count()
    noticias = list(queryset[offset:offset + POR_PAGINA])
    siguiente = offset + len(noticias)
    return {"noticias": noticias, "total": total, "siguiente": siguiente, "hay_mas": siguiente < total}
