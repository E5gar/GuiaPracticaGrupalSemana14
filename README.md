# SecurityWanka

Ecosistema de microservicios Django para autenticación y catálogo de vulnerabilidades.

Integrantes: Edgar Gago y Steven Huamanlazo Pariona.

## Arquitectura

```mermaid
flowchart LR
  C[Cliente externo: navegador o script] --> I[Ingress nginx]
  I -->|auth.securitywanka.local| A[auth-service :8000]
  I -->|catalogo.securitywanka.local| K[catalog-service :8000]
  A --> DA[(PostgreSQL authdb)]
  K --> DC[(PostgreSQL catalogdb)]
  K -->|GET /health/| A
```

## Decisiones técnicas

- Una base de datos por servicio, sin joins ni código compartido.
- El catálogo valida el JWT (HS256) localmente con el secreto compartido.
- Imágenes multi-stage con usuario sin root (UID 10001).
- Configuración en ConfigMap y credenciales en Secret. Los valores del repositorio son solo de desarrollo.
- Consistencia: cada servicio es transaccional en su propia base. Un usuario desactivado conserva su token hasta que vence (1 hora).

## Ejecución con Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up -d --build
docker compose ps
```

## Despliegue en Minikube

```powershell
minikube start --driver=docker
minikube addons enable ingress
docker compose build
minikube image load auth-service:latest
minikube image load catalog-service:latest
kubectl apply -f k8s/
kubectl get pods,svc,ingress
kubectl scale deployment auth-deploy catalog-deploy --replicas=3
```
