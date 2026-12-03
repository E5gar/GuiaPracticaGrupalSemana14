import os
import sys
import time
import uuid

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

AUTH = os.getenv("AUTH_URL", "http://localhost:8001")
CATALOGO = os.getenv("CATALOG_URL", "http://localhost:8002")


def crear_sesion():
    sesion = requests.Session()
    reintentos = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 504], allowed_methods=["GET"])
    sesion.mount("http://", HTTPAdapter(max_retries=reintentos))
    return sesion


def pedir(sesion, metodo, url, intentos=3, **opciones):
    cabeceras = opciones.pop("headers", {})
    cabeceras["X-Request-ID"] = str(uuid.uuid4())
    for intento in range(1, intentos + 1):
        try:
            respuesta = sesion.request(metodo, url, headers=cabeceras, timeout=3, **opciones)
        except requests.RequestException as error:
            print(f"{metodo} {url} intento {intento} sin respuesta: {type(error).__name__}")
            respuesta = None
        if respuesta is not None:
            print(f"{metodo} {url} -> {respuesta.status_code} X-Request-ID={respuesta.headers.get('X-Request-ID', '-')}")
            if respuesta.status_code not in (429, 503):
                return respuesta
        if intento < intentos:
            espera = 2 ** intento
            if respuesta is not None and respuesta.headers.get("Retry-After", "").isdigit():
                espera = int(respuesta.headers["Retry-After"])
            print(f"reintento en {espera} s")
            time.sleep(espera)
    return respuesta


def autenticar(sesion):
    credenciales = {"usuario": os.getenv("USUARIO", ""), "clave": os.getenv("CLAVE", "")}
    respuesta = pedir(sesion, "POST", f"{AUTH}/api/login/", json=credenciales)
    if respuesta is None or not respuesta.ok:
        sys.exit("no se pudo autenticar")
    return respuesta.json()["token"]


def main():
    sesion = crear_sesion()
    ruta = f"{CATALOGO}/api/vulnerabilidades/"
    sin_token = pedir(sesion, "GET", ruta)
    if sin_token is not None and sin_token.status_code == 401:
        print("401 esperado sin token")
    token = autenticar(sesion)
    print(f"token: {token[:25]}...")
    respuesta = pedir(sesion, "GET", ruta, headers={"Authorization": f"Bearer {token}"})
    if respuesta is None or respuesta.status_code == 503:
        sys.exit("503 catalogo no disponible")
    if respuesta.status_code == 429:
        sys.exit("429 limite de peticiones")
    if respuesta.status_code == 401:
        sys.exit("401 token rechazado")
    respuesta.raise_for_status()
    print(respuesta.json())


if __name__ == "__main__":
    main()
