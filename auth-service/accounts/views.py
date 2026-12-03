import jwt, datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response

@csrf_exempt
@api_view(['POST'])
def login(request):
    # TODO: Validar credenciales, generar JWT con exp y scope
    payload = {'user_id': 1, 'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)}
    token = jwt.encode(payload, request.META.get('JWT_SECRET', 'dev'), algorithm='HS256')
    return Response({'token': token})

@api_view(['GET'])
def health(request):
    # TODO: Validar conexión a DB y dependencias
    import psycopg2
    try:
        conn = psycopg2.connect(request.META['DATABASE_URL'])
        conn.close()
        return Response({'status': 'healthy', 'db': 'connected'})
    except Exception as e:
        return Response({'status': 'unhealthy', 'db': str(e)}, status=503)
