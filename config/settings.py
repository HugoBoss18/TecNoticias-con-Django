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
