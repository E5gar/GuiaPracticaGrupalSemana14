import os
import socket
from pathlib import Path

import dj_database_url
from corsheaders.defaults import default_headers

BASE_DIR = Path(__file__).resolve().parent.parent

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-prod")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", JWT_SECRET)
DEBUG = os.getenv("DEBUG", "0") == "1"

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000")


def lista(nombre, defecto):
    return [x.strip() for x in os.getenv(nombre, defecto).split(",") if x.strip()]


ALLOWED_HOSTS = lista("ALLOWED_HOSTS", "*")
try:
    ALLOWED_HOSTS.append(socket.gethostbyname(socket.gethostname()))
except OSError:
    pass

INSTALLED_APPS = [
    "corsheaders",
    "rest_framework",
    "catalog",
]

MIDDLEWARE = [
    "catalog.middleware.IdSolicitudMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "catalog.middleware.MetricasMiddleware",
    "catalog.middleware.JWTAuthMiddleware",
    "catalog.middleware.LimiteMiddleware",
]

ROOT_URLCONF = "catalog_service.urls"
WSGI_APPLICATION = "catalog_service.wsgi.application"

DATABASES = {
    "default": dj_database_url.config(
        env="DATABASE_URL",
        default="sqlite:///" + str(BASE_DIR / "db.sqlite3"),
        conn_max_age=60,
        conn_health_checks=True,
    )
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Lima"
USE_TZ = True

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": [],
    "UNAUTHENTICATED_USER": None,
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
}

CORS_ALLOWED_ORIGINS = lista(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
)
CORS_ALLOW_HEADERS = list(default_headers) + ["x-request-id"]
CORS_EXPOSE_HEADERS = ["X-Request-ID", "Retry-After"]

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plano": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"},
    },
    "handlers": {
        "consola": {"class": "logging.StreamHandler", "formatter": "plano"},
    },
    "loggers": {
        "solicitudes": {"handlers": ["consola"], "level": "INFO", "propagate": False},
        "catalog": {"handlers": ["consola"], "level": "INFO", "propagate": False},
    },
}
