# cuentas/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models


class UsuarioPersonalizado(AbstractUser):
    """Usuario del sistema. Guarda sus datos de redacción predeterminados para el publicador."""

    credito_edicion = models.CharField("edición predeterminada", max_length=100, blank=True)
    credito_redaccion = models.CharField("redacción predeterminada", max_length=100, blank=True)
    credito_fotografia = models.CharField("fotografía predeterminada", max_length=100, blank=True)
    credito_webmaster = models.CharField("webmaster predeterminado", max_length=100, blank=True)

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def creditos_predeterminados(self):
        """Los datos de redacción con los nombres de campo de Noticia."""
        return {
            "edicion": self.credito_edicion,
            "redaccion": self.credito_redaccion,
            "fotografia": self.credito_fotografia,
            "webmaster": self.credito_webmaster,
        }
