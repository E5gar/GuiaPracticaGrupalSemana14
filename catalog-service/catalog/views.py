import logging
import time

from django.db import connection
from django.db.models import Count, Q
from django.http import HttpResponse
from prometheus_client import CONTENT_TYPE_LATEST, Gauge, generate_latest
from rest_framework.decorators import api_view
from rest_framework.response import Response

from utils.client import call_auth_service

from .models import Vulnerabilidad

registro = logging.getLogger("catalog")

ESTADOS_VALIDOS = [clave for clave, _ in Vulnerabilidad.ESTADOS]
CACHE_AUTH = {"momento": 0.0, "valor": "unreachable"}

PENDIENTES = Gauge(
    "catalogo_vulnerabilidades_pendientes",
    "Vulnerabilidades sin mitigar por severidad",
    ["severidad"],
)
TOTAL = Gauge("catalogo_vulnerabilidades_total", "Vulnerabilidades registradas")


def estado_auth(id_solicitud):
    ahora = time.monotonic()
    if ahora - CACHE_AUTH["momento"] < 5:
        return CACHE_AUTH["valor"]
    resultado = call_auth_service(
        "/health/", request_id=id_solicitud, reintentar=False, timeout=0.8
    )
    CACHE_AUTH["valor"] = "reachable" if resultado["ok"] else "unreachable"
    CACHE_AUTH["momento"] = ahora
    return CACHE_AUTH["valor"]


@api_view(["GET"])
def lista(request):
    consulta = Vulnerabilidad.objects.all()
    severidad = request.query_params.get("severidad", "").strip()
    estado = request.query_params.get("estado", "").strip()
    texto = request.query_params.get("q", "").strip()

    if severidad:
        consulta = consulta.filter(severidad=severidad)
    if estado:
        consulta = consulta.filter(estado=estado)
    if texto:
        consulta = consulta.filter(
            Q(cve__icontains=texto)
            | Q(titulo__icontains=texto)
            | Q(sistema_afectado__icontains=texto)
        )

    return Response([v.como_dict() for v in consulta])


@api_view(["GET", "PATCH"])
def detalle(request, pk):
    try:
        vulnerabilidad = Vulnerabilidad.objects.get(pk=pk)
    except Vulnerabilidad.DoesNotExist:
        return Response({"error": "Vulnerabilidad no encontrada"}, status=404)

    if request.method == "PATCH":
        cuerpo = request.data if isinstance(request.data, dict) else {}
        extras = set(cuerpo.keys()) - {"estado"}
        nuevo = cuerpo.get("estado")
        if extras or nuevo not in ESTADOS_VALIDOS:
            return Response({"error": "Solo se puede actualizar el estado"}, status=400)
        anterior = vulnerabilidad.estado
        vulnerabilidad.estado = nuevo
        vulnerabilidad.save(update_fields=["estado", "actualizado"])
        registro.info(
            "estado actualizado cve=%s %s->%s usuario=%s id=%s",
            vulnerabilidad.cve,
            anterior,
            nuevo,
            getattr(request, "user_id", "-"),
            getattr(request, "id_solicitud", "-"),
        )

    return Response(vulnerabilidad.como_dict())


@api_view(["GET"])
def health(request):
    db = "connected"
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception as error:
        db = str(error)[:200]

    auth = estado_auth(getattr(request, "id_solicitud", None))
    sano = db == "connected"
    cuerpo = {"status": "healthy" if sano else "unhealthy", "db": db, "auth": auth}
    return Response(cuerpo, status=200 if sano else 503)


def metrics(request):
    try:
        for clave, _ in Vulnerabilidad.SEVERIDADES:
            PENDIENTES.labels(severidad=clave).set(0)
        filas = (
            Vulnerabilidad.objects.exclude(estado="mitigada")
            .values("severidad")
            .annotate(total=Count("id"))
        )
        for fila in filas:
            PENDIENTES.labels(severidad=fila["severidad"]).set(fila["total"])
        TOTAL.set(Vulnerabilidad.objects.count())
    except Exception:
        pass
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)
