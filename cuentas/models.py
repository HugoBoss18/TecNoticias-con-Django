# cuentas/models.py
from django.contrib.auth.models import AbstractUser


class UsuarioPersonalizado(AbstractUser):
    """Usuario del sistema. Por ahora es igual al de Django; queda listo para agregarle campos."""

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
