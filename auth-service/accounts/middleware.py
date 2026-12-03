import logging
import os
import re
import threading
import time
import uuid
from collections import defaultdict, deque

from django.http import JsonResponse
from prometheus_client import Counter, Histogram

registro = logging.getLogger("solicitudes")
PATRON_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
RUTAS_TECNICAS = ("/health/", "/metrics", "/metrics/")

SOLICITUDES = Counter(
    "auth_solicitudes_total",
    "Solicitudes HTTP atendidas por el servicio de autenticacion",
    ["metodo", "ruta", "estado"],
)
DURACION = Histogram(
    "auth_solicitud_segundos",
    "Duracion de las solicitudes en segundos",
    ["ruta"],
)


def ruta_de(request):
    coincidencia = getattr(request, "resolver_match", None)
    if coincidencia and coincidencia.route:
        return coincidencia.route
    return "otras"


class IdSolicitudMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        recibido = request.headers.get("X-Request-ID", "")
        request.id_solicitud = recibido if PATRON_ID.match(recibido) else uuid.uuid4().hex
        inicio = time.perf_counter()
        respuesta = self.get_response(request)
        respuesta["X-Request-ID"] = request.id_solicitud
        milis = (time.perf_counter() - inicio) * 1000
        nivel = logging.DEBUG if request.path in RUTAS_TECNICAS else logging.INFO
        registro.log(
            nivel,
            "id=%s %s %s %s %.0fms",
            request.id_solicitud,
            request.method,
            request.path,
            respuesta.status_code,
            milis,
        )
        return respuesta


class MetricasMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        inicio = time.perf_counter()
        respuesta = self.get_response(request)
        if request.path not in RUTAS_TECNICAS:
            ruta = ruta_de(request)
            SOLICITUDES.labels(request.method, ruta, str(respuesta.status_code)).inc()
            DURACION.labels(ruta).observe(time.perf_counter() - inicio)
        return respuesta


class LimiteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.ventana = int(os.getenv("LIMITE_VENTANA", "60"))
        self.maximo = int(os.getenv("LIMITE_MAXIMO", "10"))
        self.registros = defaultdict(deque)
        self.cerrojo = threading.Lock()

    def origen(self, request):
        reenviado = request.headers.get("X-Forwarded-For", "")
        if reenviado:
            return reenviado.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "desconocido")

    def consumir(self, clave):
        ahora = time.monotonic()
        with self.cerrojo:
            if len(self.registros) > 5000:
                self.registros.clear()
            cola = self.registros[clave]
            while cola and ahora - cola[0] > self.ventana:
                cola.popleft()
            if len(cola) >= self.maximo:
                return max(1, int(self.ventana - (ahora - cola[0])) + 1)
            cola.append(ahora)
            return 0

    def __call__(self, request):
        if request.method == "POST" and request.path == "/api/login/":
            espera = self.consumir(self.origen(request))
            if espera:
                respuesta = JsonResponse({"error": "Demasiados intentos de acceso"}, status=429)
                respuesta["Retry-After"] = str(espera)
                return respuesta
        return self.get_response(request)
