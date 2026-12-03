import logging
import os
import re
import threading
import time
import uuid
from collections import defaultdict, deque

import jwt
from django.conf import settings
from django.http import JsonResponse
from prometheus_client import Counter, Histogram

registro = logging.getLogger("solicitudes")
PATRON_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
RUTAS_TECNICAS = ("/health/", "/metrics", "/metrics/")

SOLICITUDES = Counter(
    "catalogo_solicitudes_total",
    "Solicitudes HTTP atendidas por el catalogo",
    ["metodo", "ruta", "estado"],
)
DURACION = Histogram(
    "catalogo_solicitud_segundos",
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
            "id=%s usuario=%s %s %s %s %.0fms",
            request.id_solicitud,
            getattr(request, "user_id", "-"),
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


class JWTAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "OPTIONS" or request.path in RUTAS_TECNICAS:
            return self.get_response(request)

        cabecera = request.headers.get("Authorization", "")
        if not cabecera.startswith("Bearer "):
            return JsonResponse({"error": "Token ausente"}, status=401)

        token = cabecera[7:].strip()
        if not token:
            return JsonResponse({"error": "Token ausente"}, status=401)

        try:
            carga = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=["HS256"],
                issuer="auth-service",
                leeway=10,
                options={"require": ["exp", "user_id", "iss"]},
            )
        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token vencido"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Token invalido"}, status=403)

        alcance = str(carga.get("scope", "")).split()
        necesario = "catalogo:leer" if request.method in ("GET", "HEAD") else "catalogo:escribir"
        if necesario not in alcance:
            return JsonResponse({"error": "Alcance insuficiente"}, status=403)

        request.user_id = carga["user_id"]
        request.usuario = carga.get("usuario", "")
        return self.get_response(request)


class LimiteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.ventana = int(os.getenv("LIMITE_VENTANA", "60"))
        self.maximo = int(os.getenv("LIMITE_MAXIMO", "120"))
        self.registros = defaultdict(deque)
        self.cerrojo = threading.Lock()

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
        if request.method == "OPTIONS" or request.path in RUTAS_TECNICAS:
            return self.get_response(request)
        espera = self.consumir(str(getattr(request, "user_id", "anonimo")))
        if espera:
            respuesta = JsonResponse({"error": "Limite de peticiones alcanzado"}, status=429)
            respuesta["Retry-After"] = str(espera)
            return respuesta
        return self.get_response(request)
