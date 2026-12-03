import os
import uuid

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

reintentos = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=["GET"],
    raise_on_status=False,
)

sesion = requests.Session()
sesion.mount("http://", HTTPAdapter(max_retries=reintentos))
sesion.mount("https://", HTTPAdapter(max_retries=reintentos))

sesion_directa = requests.Session()


def call_auth_service(endpoint, headers=None, request_id=None, reintentar=True, timeout=3):
    base = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000").rstrip("/")
    cabeceras = dict(headers or {})
    cabeceras.setdefault("X-Request-ID", request_id or uuid.uuid4().hex)
    cliente = sesion if reintentar else sesion_directa

    try:
        respuesta = cliente.get(base + endpoint, headers=cabeceras, timeout=timeout)
    except requests.RequestException as error:
        return {
            "ok": False,
            "status": 503,
            "request_id": cabeceras["X-Request-ID"],
            "error": str(error),
        }

    try:
        datos = respuesta.json()
    except ValueError:
        datos = None

    return {
        "ok": respuesta.ok,
        "status": respuesta.status_code,
        "request_id": cabeceras["X-Request-ID"],
        "datos": datos,
    }
