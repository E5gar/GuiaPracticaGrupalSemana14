import requests, os
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
session.mount('http://', HTTPAdapter(max_retries=retry))

def call_auth_service(endpoint: str, headers: dict = None):
    url = os.getenv('AUTH_SERVICE_URL', 'http://auth-service:8000') + endpoint
    headers = headers or {}
    headers.setdefault('X-Request-ID', os.urandom(16).hex())
    try:
        return session.get(url, headers=headers, timeout=3)
    except requests.RequestException as e:
        return {'error': str(e), 'status': 503}
