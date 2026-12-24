import datetime
import re
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connections, transaction

from noticias.limpieza import limpiar_html
from noticias.models import Foto, Noticia

ORIGEN_IMAGENES = Path(settings.BASE_DIR) / "data" / "imagenes_noticias"
EXT_VALIDA = re.compile(r"^[A-Za-z0-9]{2,5}$")


def texto(valor, largo=None):
    valor = (valor or "").strip()
    return valor[:largo] if largo else valor


class Command(BaseCommand):
    help = "Importa las noticias y fotos de la base 'legacy' al esquema nuevo de Django."

    def add_arguments(self, parser):
        parser.add_argument(
            "--borrar", action="store_true",
            help="Borra las noticias y fotos actuales antes de importar (para reimportar).",
        )

    def handle(self, *args, **opciones):
        if Noticia.objects.exists() and not opciones["borrar"]:
            raise CommandError("Ya hay noticias en la base. Usa --borrar para reimportar desde cero.")

        cur = connections["legacy"].cursor()
        cur.execute(
            "SELECT id_noticia, titulo, introduccion, contenido, fecha, edicion, redaccion, "
            "fotografia, webmaster, leida, habilitada FROM tec_noticias ORDER BY id_noticia"
        )
        filas_noticias = cur.fetchall()
        cur.execute("SELECT id_foto, id_noticia, pie, ext FROM tec_fotos ORDER BY id_foto")
        filas_fotos = cur.fetchall()

        noticias = []
        for (id_, titulo, intro, contenido, fecha, edicion, redaccion,
             fotografia, webmaster, leida, habilitada) in filas_noticias:
            noticias.append(Noticia(
                id=id_,  # se conserva el id original
                titulo=texto(titulo, 200) or f"(Sin título {id_})",
                introduccion=texto(intro),
                contenido=limpiar_html(contenido),
                fecha=fecha if isinstance(fecha, datetime.date) else None,
                edicion=texto(edicion, 100),
                redaccion=texto(redaccion, 100),
                fotografia=texto(fotografia, 100),
                webmaster=texto(webmaster, 100),
                leida=leida or 0,
                publicada=str(habilitada) == "1",
            ))
        ids_noticias = {n.id for n in noticias}

        fotos, omitidas = [], 0
        for id_foto, id_noticia, pie, ext in filas_fotos:
            ext = (ext or "").strip()
            if id_noticia not in ids_noticias or not EXT_VALIDA.match(ext):
                omitidas += 1
                continue
            fotos.append(Foto(
                id=id_foto,  # se conserva el id original
                noticia_id=id_noticia,
                pie=texto(pie, 255),
                imagen=f"noticias/{id_foto}.{ext}",
            ))

        with transaction.atomic():
            if opciones["borrar"]:
                Foto.objects.all().delete()
                Noticia.objects.all().delete()
            Noticia.objects.bulk_create(noticias, batch_size=500)
            Foto.objects.bulk_create(fotos, batch_size=1000)

        # Copiar los archivos que sí existen en data/imagenes_noticias
        destino = Path(settings.MEDIA_ROOT) / "noticias"
        destino.mkdir(parents=True, exist_ok=True)
        copiadas = faltantes = 0
        for foto in fotos:
            nombre = Path(foto.imagen.name).name
            origen = ORIGEN_IMAGENES / nombre
            if origen.is_file():
                shutil.copy2(origen, destino / nombre)
                copiadas += 1
            else:
                faltantes += 1

        publicadas = sum(1 for n in noticias if n.publicada)
        self.stdout.write(self.style.SUCCESS("Importación terminada"))
        self.stdout.write(f"  Noticias: {len(noticias)} ({publicadas} publicadas, {len(noticias) - publicadas} borradores)")
        self.stdout.write(f"  Fotos: {len(fotos)} importadas, {omitidas} omitidas (sin noticia o extensión inválida)")
        self.stdout.write(f"  Archivos: {copiadas} copiados a media/noticias, {faltantes} sin archivo local")
