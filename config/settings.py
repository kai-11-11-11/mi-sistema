from pathlib import Path

import pymysql

from .entorno import cargar_dotenv, obtener_variable

pymysql.install_as_MySQLdb()

BASE_DIR = Path(__file__).resolve().parent.parent
cargar_dotenv(BASE_DIR)

SECRET_KEY = obtener_variable("SECRET_KEY", default="django-inseguro-cambiar-en-desarrollo")
DEBUG = obtener_variable("DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = obtener_variable("ALLOWED_HOSTS", default="127.0.0.1,localhost,testserver,0.0.0.0", cast=list)

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "app_duenos.apps.AppDuenosConfig",
    "app_discotecas.apps.AppDiscotecasConfig",
    "app_eventos.apps.AppEventosConfig",
    "app_promociones.apps.AppPromocionesConfig",
    "app_resenas.apps.AppResenasConfig",
    "app_panel.apps.AppPanelConfig",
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
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "config.context_processors.dueno_autenticado",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DB_ENGINE = obtener_variable("DB_ENGINE", default="config.db_backends.mysql_compat")

if DB_ENGINE == "django.db.backends.sqlite3":
    DATABASES = {
        "default": {
            "ENGINE": DB_ENGINE,
            "NAME": BASE_DIR / obtener_variable("SQLITE_NAME", default="db.sqlite3"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": DB_ENGINE,
            "NAME": obtener_variable("DB_NAME", default="waso_la_noche"),
            "USER": obtener_variable("DB_USER", default="root"),
            "PASSWORD": obtener_variable("DB_PASSWORD", default=""),
            "HOST": obtener_variable("DB_HOST", default="127.0.0.1"),
            "PORT": obtener_variable("DB_PORT", default="3306"),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "es"
TIME_ZONE = obtener_variable("TIME_ZONE", default="America/La_Paz")
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
SESSION_COOKIE_NAME = "waso_sessionid"
LOGIN_URL = "duenos:login"
