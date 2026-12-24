# cuentas/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models


class UsuarioPersonalizado(AbstractUser):
    """Usuario del panel. Tiene un rol y sus datos de redacción predeterminados para el publicador."""

    class Rol(models.TextChoices):
        ADMINISTRADOR = "administrador", "Administrador"
        REDACTOR = "redactor", "Redactor"

    rol = models.CharField(max_length=20, choices=Rol.choices, default=Rol.REDACTOR)

    credito_edicion = models.CharField("edición predeterminada", max_length=100, blank=True)
    credito_redaccion = models.CharField("redacción predeterminada", max_length=100, blank=True)
    credito_fotografia = models.CharField("fotografía predeterminada", max_length=100, blank=True)
    credito_webmaster = models.CharField("webmaster predeterminado", max_length=100, blank=True)

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def save(self, *args, **kwargs):
        # Un superusuario (por ejemplo, el de createsuperuser) siempre es administrador.
        if self.is_superuser:
            self.rol = self.Rol.ADMINISTRADOR
        super().save(*args, **kwargs)

    @property
    def es_administrador(self):
        return self.is_superuser or self.rol == self.Rol.ADMINISTRADOR

    def puede_editar(self, noticia):
        """El administrador edita, publica y elimina todas; el redactor solo las que él creó."""
        return self.es_administrador or (noticia.autor_id is not None and noticia.autor_id == self.pk)

    def creditos_predeterminados(self):
        """Los datos de redacción con los nombres de campo de Noticia."""
        return {
            "edicion": self.credito_edicion,
            "redaccion": self.credito_redaccion,
            "fotografia": self.credito_fotografia,
            "webmaster": self.credito_webmaster,
        }
