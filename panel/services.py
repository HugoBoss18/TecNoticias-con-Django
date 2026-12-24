# panel/services.py
from django.db import transaction
from django.db.models import Q

from noticias.limpieza import limpiar_html
from noticias.models import Foto, Noticia

POR_PAGINA = 15


# ---------------------------------------------------------------- Lista de noticias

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
    queryset = Noticia.objects.select_related("categoria", "autor").prefetch_related("fotos")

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


# ---------------------------------------------------------------- Publicador

def guardar_noticia(formulario, usuario, archivos, pies_nuevos, pies_existentes, eliminar_ids, publicar):
    """Guarda la noticia, sus fotos nuevas, los pies editados y las fotos quitadas, todo junto.

    - formulario: FormularioNoticia ya válido (con instance si es edición).
    - archivos / pies_nuevos: imágenes nuevas y su pie, en el mismo orden.
    - pies_existentes: {id_foto: pie} de las fotos que ya tenía la noticia.
    - eliminar_ids: ids de fotos que el usuario quitó.
    - publicar: True la publica; False conserva el estado que tenía (al editar).
    Si algo falla, no queda nada a medias: se deshace la base y se borran los archivos nuevos.
    """
    archivos_nuevos = []
    try:
        with transaction.atomic():
            noticia = formulario.save(commit=False)
            noticia.contenido = limpiar_html(noticia.contenido)
            if noticia.pk is None:
                noticia.autor = usuario
            if publicar:
                noticia.publicada = True
            noticia.save()

            fotos_actuales = noticia.fotos.all()
            quitadas = list(fotos_actuales.filter(pk__in=eliminar_ids))
            for foto in fotos_actuales.exclude(pk__in=eliminar_ids):
                pie = pies_existentes.get(foto.pk)
                if pie is not None and pie.strip()[:255] != foto.pie:
                    foto.pie = pie.strip()[:255]
                    foto.save(update_fields=["pie"])

            for archivo, pie in zip(archivos, pies_nuevos):
                foto = Foto(noticia=noticia, pie=(pie or "").strip()[:255])
                foto.imagen.save(archivo.name, archivo, save=False)
                archivos_nuevos.append(foto.imagen.name)
                foto.save()

            for foto in quitadas:
                foto.delete()
            # Los archivos de las fotos quitadas se borran solo si todo se guardó bien.
            transaction.on_commit(lambda: borrar_archivos(quitadas))
    except Exception:
        for nombre in archivos_nuevos:
            Foto.imagen.field.storage.delete(nombre)
        raise
    return noticia


def eliminar_noticia(noticia):
    """Borra la noticia con sus fotos y, al confirmar la transacción, sus archivos."""
    fotos = list(noticia.fotos.all())
    with transaction.atomic():
        noticia.delete()
        transaction.on_commit(lambda: borrar_archivos(fotos))


def borrar_archivos(fotos):
    for foto in fotos:
        if foto.imagen and foto.imagen.storage.exists(foto.imagen.name):
            foto.imagen.storage.delete(foto.imagen.name)
