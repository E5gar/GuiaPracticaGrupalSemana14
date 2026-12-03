from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class Analista(models.Model):
    usuario = models.CharField(max_length=60, unique=True)
    nombre = models.CharField(max_length=120)
    rol = models.CharField(max_length=40, default="analista")
    clave_hash = models.CharField(max_length=128)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["usuario"]

    def fijar_clave(self, clave):
        self.clave_hash = make_password(clave)

    def validar_clave(self, clave):
        return check_password(clave, self.clave_hash)

    def __str__(self):
        return self.usuario
