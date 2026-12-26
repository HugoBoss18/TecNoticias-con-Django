# cuentas/limite.py
# Límite de intentos fallidos al iniciar sesión (panel y admin de Django). Usa el caché de Django
# (CACHES en config/settings.py), sin tablas ni librerías extra.
import hashlib

from django.conf import settings
from django.core.cache import cache

from .models import UsuarioPersonalizado

MAX_INTENTOS = 5
SEGUNDOS = 15 * 60


def ip_del_visitante(request):
    """REMOTE_ADDR o, detrás de un proxy, la primera IP de X-Forwarded-For.

    El proxy debe reemplazar el X-Forwarded-For que mande el visitante (ver el README): si solo
    le agrega su IP, cualquiera podría inventar la primera y saltarse el límite.
    """
    if settings.DETRAS_DE_PROXY:
        primera = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
        if primera:
            return primera
    return request.META.get("REMOTE_ADDR", "")


def claves(request, nombre):
    """Un lugar del caché por cada intento permitido para esta IP y este usuario."""
    # MariaDB no distingue mayúsculas ni acentos: «admin» y «ÁDMIN» son la misma cuenta. Por eso
    # se cuenta por id cuando la cuenta existe y por el texto cuando no.
    pk = UsuarioPersonalizado.objects.filter(username=nombre).values_list("pk", flat=True).first()
    cuenta = f"id:{pk}" if pk else f"nombre:{nombre.casefold()}"
    huella = hashlib.sha256(f"{ip_del_visitante(request)}|{cuenta}".encode()).hexdigest()
    return [f"intento-login:{huella}:{numero}" for numero in range(MAX_INTENTOS)]


def apartar_intento(request, nombre):
    """Ocupa un lugar durante 15 minutos. Devuelve False si ya no quedan: está bloqueado.

    Se llama antes de revisar la contraseña, para que muchos envíos a la vez no pasen del límite.
    """
    return any(cache.add(clave, True, SEGUNDOS) for clave in claves(request, nombre))


def reiniciar_intentos(request, nombre):
    """Al entrar bien, los intentos fallidos se olvidan."""
    cache.delete_many(claves(request, nombre))
