import datetime
import logging

import jwt
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.db import connection
from django.http import HttpResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Analista

registro = logging.getLogger("accounts")

HASH_RELLENO = make_password("relleno-sin-uso")
VIGENCIA = datetime.timedelta(hours=1)
ALCANCE = "catalogo:leer catalogo:escribir"

ACCESOS = Counter(
    "auth_accesos_total",
    "Intentos de acceso segun resultado",
    ["resultado"],
)


@api_view(["POST"])
def login(request):
    datos = request.data if isinstance(request.data, dict) else {}
    usuario = str(datos.get("usuario", "")).strip()
    clave = str(datos.get("clave", ""))

    if not usuario or not clave:
        return Response({"error": "Usuario y clave son obligatorios"}, status=400)

    analista = Analista.objects.filter(usuario=usuario, activo=True).first()
    if analista is None:
        check_password(clave, HASH_RELLENO)
        valido = False
    else:
        valido = analista.validar_clave(clave)

    id_solicitud = getattr(request, "id_solicitud", "-")

    if not valido:
        ACCESOS.labels("rechazado").inc()
        registro.warning("acceso rechazado usuario=%s id=%s", usuario[:60], id_solicitud)
        return Response({"error": "Credenciales incorrectas"}, status=401)

    ahora = datetime.datetime.now(datetime.timezone.utc)
    carga = {
        "user_id": analista.id,
        "usuario": analista.usuario,
        "nombre": analista.nombre,
        "rol": analista.rol,
        "scope": ALCANCE,
        "iss": "auth-service",
        "iat": ahora,
        "exp": ahora + VIGENCIA,
    }
    token = jwt.encode(carga, settings.JWT_SECRET, algorithm="HS256")

    ACCESOS.labels("concedido").inc()
    registro.info("acceso concedido usuario=%s id=%s", analista.usuario, id_solicitud)
    return Response({"token": token})


@api_view(["GET"])
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return Response({"status": "healthy", "db": "connected"})
    except Exception as error:
        return Response({"status": "unhealthy", "db": str(error)[:200]}, status=503)


def metrics(request):
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)
