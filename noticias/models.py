import os
import uuid

from django.conf import settings
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "categoría"
        verbose_name_plural = "categorías"

    def __str__(self):
        return self.nombre


class NoticiaQuerySet(models.QuerySet):
    def publicadas(self):
        return self.filter(publicada=True)


class Noticia(models.Model):
    titulo = models.CharField("título", max_length=200)
    introduccion = models.TextField("introducción", blank=True)
    contenido = models.TextField(blank=True)
    fecha = models.DateField(null=True, blank=True, db_index=True)
    categoria = models.ForeignKey(
        Categoria, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="noticias", verbose_name="categoría",
    )

    # Datos de redacción (créditos)
    edicion = models.CharField("edición", max_length=100, blank=True)
    redaccion = models.CharField("redacción", max_length=100, blank=True)
    fotografia = models.CharField("fotografía", max_length=100, blank=True)
    webmaster = models.CharField(max_length=100, blank=True)

    leida = models.PositiveIntegerField("lecturas", default=0)
    publicada = models.BooleanField(default=False, db_index=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="noticias",
    )
    creada = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    objects = NoticiaQuerySet.as_manager()

    class Meta:
        ordering = ["-fecha", "-id"]
        verbose_name = "noticia"
        verbose_name_plural = "noticias"

    def __str__(self):
        return self.titulo

    @property
    def portada(self):
        """La primera foto de la noticia (la de menor id), como en el sistema original."""
        return self.fotos.order_by("id").first()


def ruta_foto(instance, filename):
    """Las fotos nuevas se guardan con un nombre aleatorio; las importadas conservan {id}.{ext}."""
    ext = os.path.splitext(filename)[1].lower()
    return f"noticias/{uuid.uuid4().hex}{ext}"


class Foto(models.Model):
    noticia = models.ForeignKey(Noticia, on_delete=models.CASCADE, related_name="fotos")
    imagen = models.ImageField(upload_to=ruta_foto, max_length=255)
    pie = models.CharField("pie de foto", max_length=255, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "foto"
        verbose_name_plural = "fotos"

    def __str__(self):
        return self.pie or os.path.basename(self.imagen.name)

    @property
    def existe_archivo(self):
        return bool(self.imagen) and self.imagen.storage.exists(self.imagen.name)
