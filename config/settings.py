"""
config/settings.py
Configuración de Tec Noticias (Django 5.2). Los valores sensibles se leen del .env.
"""

from pathlib import Path

from django.contrib.messages import constants as messages
from environs import Env

env = Env()
env.read_env()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = env.str("SECRET_KEY")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])


# Seguridad y HTTPS. Sin estas variables en el .env, todo funciona por HTTP como en desarrollo.

# Orígenes con esquema (https://...) de los que se aceptan formularios, además del propio sitio.
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

# True solo si Nginx o Apache reciben las visitas y escriben ellos mismos X-Forwarded-Proto y
# X-Forwarded-For. También lo usa cuentas/limite.py para conocer la IP del visitante.
DETRAS_DE_PROXY = env.bool("DETRAS_DE_PROXY", default=False)
if DETRAS_DE_PROXY:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Cookies solo por HTTPS y redirección de HTTP a HTTPS.
USAR_HTTPS = env.bool("USAR_HTTPS", default=False)
SESSION_COOKIE_SECURE = USAR_HTTPS
CSRF_COOKIE_SECURE = USAR_HTTPS
SECURE_SSL_REDIRECT = USAR_HTTPS

# HSTS: el navegador recuerda durante estos segundos que el sitio y sus subdominios solo usan
# HTTPS. No se puede deshacer rápido: conviene empezar con un valor bajo.
SECURE_HSTS_SECONDS = env.int("HSTS_SEGUNDOS", default=0)
SECURE_HSTS_INCLUDE_SUBDOMAINS = SECURE_HSTS_SECONDS > 0

# Encabezados de seguridad (son los valores de Django, aquí explícitos). Ninguna página del sitio
# se muestra dentro de un iframe; el del editor TinyMCE no carga una dirección del sitio.
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"


# Aplicaciones

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Paquetes de terceros
    "crispy_forms",
    "crispy_bootstrap5",
    # Apps locales
    "cuentas",
    "paginas",
    "noticias",
    "panel",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "plantillas"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Base de datos: MariaDB.
# "default" es la base de Django; "legacy" guarda el respaldo del sistema anterior
# y solo la usa el comando importar_legacy.

def conexion_mariadb(nombre):
    return {
        "ENGINE": "django.db.backends.mysql",
        "NAME": nombre,
        "HOST": env.str("DB_HOST", default="db"),
        "PORT": env.str("DB_PORT", default="3306"),
        "USER": env.str("DB_USER"),
        "PASSWORD": env.str("DB_PASSWORD"),
        "OPTIONS": {"charset": "utf8mb4"},
    }


DATABASES = {
    "default": conexion_mariadb(env.str("DB_NAME")),
    "legacy": conexion_mariadb(env.str("DB_LEGACY_NAME", default="legacy")),
}


# Caché. Guarda los intentos fallidos de inicio de sesión (cuentas/limite.py).
# Por defecto vive en la memoria de cada proceso. Con varios procesos (Gunicorn con varios workers)
# cada uno llevaría su propia cuenta: CACHE_CARPETA indica una carpeta que comparten todos.

CACHE_CARPETA = env.str("CACHE_CARPETA", default="")

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        # Con el límite normal (300) sería fácil llenar el caché y borrar los intentos guardados.
        "OPTIONS": {"MAX_ENTRIES": 10000},
    }
}
if CACHE_CARPETA:
    CACHES["default"]["BACKEND"] = "django.core.cache.backends.filebased.FileBasedCache"
    CACHES["default"]["LOCATION"] = BASE_DIR / CACHE_CARPETA


# Contraseñas

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Idioma y zona horaria

LANGUAGE_CODE = "es-mx"
TIME_ZONE = "America/Mexico_City"
USE_I18N = True
USE_TZ = True


# Archivos estáticos e imágenes subidas

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Usuarios y sesión

AUTH_USER_MODEL = "cuentas.UsuarioPersonalizado"

LOGIN_URL = "cuentas:entrar"
LOGIN_REDIRECT_URL = "panel:inicio"
LOGOUT_REDIRECT_URL = "cuentas:entrar"


# Formularios con Bootstrap

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# Mensajes con las clases de alerta de Bootstrap
MESSAGE_TAGS = {messages.ERROR: "danger"}


# Registros: avisos y errores a la consola (stdout), incluidos los errores 500 de django.request,
# que llegan hasta "root". LOG_LEVEL puede ser DEBUG, INFO, WARNING, ERROR o CRITICAL.

LOG_LEVEL = env.str("LOG_LEVEL", default="INFO").upper()

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"solo_con_debug": {"()": "django.utils.log.RequireDebugTrue"}},
    "formatters": {
        "simple": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "consola": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "simple",
            # En desarrollo, como hace Django: las pruebas (que apagan DEBUG) no llenan la consola.
            "filters": ["solo_con_debug"] if DEBUG else [],
        },
    },
    "root": {"handlers": ["consola"], "level": LOG_LEVEL},
    "loggers": {"django": {"level": LOG_LEVEL}},
}
