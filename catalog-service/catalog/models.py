from django.db import models


class Vulnerabilidad(models.Model):
    SEVERIDADES = [
        ("critica", "Crítica"),
        ("alta", "Alta"),
        ("media", "Media"),
        ("baja", "Baja"),
    ]
    ESTADOS = [
        ("abierta", "Abierta"),
        ("mitigando", "Mitigando"),
        ("mitigada", "Mitigada"),
    ]

    cve = models.CharField(max_length=24, unique=True)
    titulo = models.CharField(max_length=200)
    severidad = models.CharField(max_length=10, choices=SEVERIDADES)
    cvss = models.DecimalField(max_digits=3, decimal_places=1)
    sistema_afectado = models.CharField(max_length=160)
    estado = models.CharField(max_length=12, choices=ESTADOS, default="abierta")
    descripcion = models.TextField()
    mitigacion = models.TextField()
    fecha_publicacion = models.DateField()
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-cvss", "cve"]
        verbose_name_plural = "vulnerabilidades"
        indexes = [models.Index(fields=["severidad", "estado"])]

    def como_dict(self):
        return {
            "id": self.id,
            "cve": self.cve,
            "titulo": self.titulo,
            "severidad": self.severidad,
            "cvss": float(self.cvss),
            "sistema_afectado": self.sistema_afectado,
            "estado": self.estado,
            "descripcion": self.descripcion,
            "mitigacion": self.mitigacion,
            "fecha_publicacion": self.fecha_publicacion.isoformat(),
        }

    def __str__(self):
        return self.cve
