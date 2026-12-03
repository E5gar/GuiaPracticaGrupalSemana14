import os

from django.contrib.auth.hashers import make_password
from django.db import migrations

ANALISTAS = [
    ("analista", "Analista Blue Team", "analista"),
    ("supervisor", "Supervisor SOC", "supervisor"),
]


def cargar(apps, schema_editor):
    Analista = apps.get_model("accounts", "Analista")
    clave = os.getenv("CLAVE_INICIAL", "Wanka-2026")
    for usuario, nombre, rol in ANALISTAS:
        Analista.objects.get_or_create(
            usuario=usuario,
            defaults={"nombre": nombre, "rol": rol, "clave_hash": make_password(clave)},
        )


def quitar(apps, schema_editor):
    Analista = apps.get_model("accounts", "Analista")
    Analista.objects.filter(usuario__in=[a[0] for a in ANALISTAS]).delete()


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]

    operations = [migrations.RunPython(cargar, quitar)]
