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

## Matriz de comunicación

| Origen y destino | Método y endpoint | Cabeceras | Timeout | Reintentos |
|---|---|---|---|---|
| Cliente a auth | POST /api/login/ | X-Request-ID | 3 s | Front: 2 ante 5xx o red. Script: 3 intentos ante 429, 503 o red |
| Cliente a catálogo | GET /api/vulnerabilidades/ y /{id}/ | Authorization, X-Request-ID | 3 s | Igual que el anterior |
| Front a catálogo | PATCH /api/vulnerabilidades/{id}/ | Authorization, X-Request-ID | 3 s | 2 ante 5xx o red |
| Catálogo a auth | GET /health/ | X-Request-ID | 0.8 s | Sin reintentos, resultado en caché 5 s |
| Kubernetes a servicios | GET /health/ | Host: localhost | 5 s | Según readinessProbe |
| Monitoreo a servicios | GET /metrics | Ninguna | No aplica | No aplica |

Códigos: 401 token ausente o vencido, 403 token inválido, 429 límite con Retry-After, 503 dependencia caída.

Límites: 10 intentos de login por minuto por origen y 120 peticiones por minuto por usuario en el catálogo. El contador vive en la memoria de cada proceso, no es global entre réplicas.

## Reflexión técnica

### ¿Cuándo justifica un monolito o microservicios?
Un monolito conviene con un equipo pequeño y un dominio poco separado: se despliega y depura con menos esfuerzo. Los microservicios se justifican cuando hay contextos claros, equipos independientes o necesidades de escalado distintas, y se acepta el costo en red, consistencia y observabilidad.

### ¿Qué falla primero si se omite readinessProbe?
Kubernetes envía tráfico apenas arranca el contenedor, aunque Django o la base no estén listos. Lo primero que se ve son peticiones con error durante despliegues y escalados.

### ¿Cómo escala Kubernetes sin downtime?
El Deployment crea réplicas nuevas y el Service solo les envía tráfico cuando pasan la readinessProbe. En actualizaciones usamos maxSurge 1 y maxUnavailable 0, de modo que no se retira un pod antes de tener su reemplazo listo.

## Evidencias

### kubectl get pods, svc e ingress
![Pods, servicios e ingress](docs/capturas/33-pods-svc-ingress.png)

### Logs de contenedores
![Logs](docs/capturas/22-logs.png)

### Escalado a 3 réplicas
![Escalado](docs/capturas/32-escalado-3-replicas.png)

### Respuesta JWT válida
![JWT](docs/capturas/25-jwt-catalogo.png)
