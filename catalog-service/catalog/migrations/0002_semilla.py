import datetime
from decimal import Decimal

from django.db import migrations

D = datetime.date

DATOS = [
    ("CVE-2024-3094", "Puerta trasera en xz Utils (liblzma)", "critica", "10.0",
     "Imágenes base Debian sid del registro interno", "mitigada",
     "Las versiones 5.6.0 y 5.6.1 de xz incluyen código malicioso que altera la autenticación de sshd cuando se enlaza con liblzma.",
     "Volver a xz 5.4.6, reconstruir las imágenes base y rotar las claves SSH de los hosts que las usaron.",
     D(2024, 3, 29)),
    ("CVE-2021-44228", "Ejecución remota de código en Apache Log4j2", "critica", "10.0",
     "Servicio legado de reportes (Java 11, log4j 2.14.1)", "mitigando",
     "Una cadena JNDI dentro de un campo registrado permite cargar y ejecutar clases remotas en el servidor.",
     "Actualizar a log4j 2.17.1 o superior y bloquear el tráfico saliente LDAP y RMI desde la subred de aplicaciones.",
     D(2021, 12, 10)),
    ("CVE-2024-3400", "Inyección de comandos en GlobalProtect de PAN-OS", "critica", "10.0",
     "Firewall perimetral PAN-OS 10.2", "abierta",
     "Un atacante sin autenticación puede ejecutar comandos como root a través de la función GlobalProtect.",
     "Aplicar el hotfix del fabricante, activar la firma de prevención de amenazas y revisar el equipo en busca de persistencia.",
     D(2024, 4, 12)),
    ("CVE-2018-1002105", "Escalada de privilegios en el servidor de API de Kubernetes", "critica", "9.8",
     "Clúster de pruebas Kubernetes 1.10", "mitigada",
     "Una conexión mal manejada permite que un usuario con pocos permisos alcance backends arbitrarios con las credenciales del servidor de API.",
     "Actualizar a 1.10.11, 1.11.5 o 1.12.3 y restringir el acceso de red al puerto del servidor de API.",
     D(2018, 12, 5)),
    ("CVE-2023-38545", "Desbordamiento de búfer en curl con proxy SOCKS5", "critica", "9.8",
     "Contenedores de ingesta sobre Alpine 3.18", "mitigando",
     "Un nombre de host muy largo durante el handshake SOCKS5 provoca un desbordamiento de memoria dinámica en libcurl.",
     "Actualizar curl a 8.4.0 y evitar socks5h en los scripts de despliegue hasta completar la actualización.",
     D(2023, 10, 11)),
    ("CVE-2022-22965", "Spring4Shell: ejecución remota de código en Spring Framework", "critica", "9.8",
     "API de convenios (Spring MVC 5.3.17 sobre Tomcat 9)", "mitigada",
     "El enlace de datos permite manipular el cargador de clases y escribir una web shell en aplicaciones empaquetadas como WAR.",
     "Actualizar a Spring Framework 5.3.18 y migrar el empaquetado a un JAR ejecutable.",
     D(2022, 4, 1)),
    ("CVE-2023-34362", "Inyección SQL en MOVEit Transfer", "critica", "9.8",
     "Intercambio de archivos con proveedores externos", "abierta",
     "Una inyección SQL sin autenticación en la aplicación web permite leer y modificar la base de datos y desplegar un webshell.",
     "Instalar el parche del fabricante, dejar el servidor detrás de VPN y revisar archivos y tareas creados desde finales de mayo de 2023.",
     D(2023, 6, 2)),
    ("CVE-2024-21626", "Fuga de contenedor en runc por descriptor de archivo", "alta", "8.6",
     "Nodos worker Kubernetes (runc 1.1.11)", "mitigando",
     "Un descriptor de archivo interno filtrado permite que un contenedor malicioso acceda al sistema de archivos del host.",
     "Actualizar runc a 1.1.12 y no ejecutar imágenes de origen desconocido.",
     D(2024, 1, 31)),
    ("CVE-2024-6387", "Condición de carrera en sshd (regreSSHion)", "alta", "8.1",
     "Bastión SSH de producción (OpenSSH 9.7p1)", "mitigando",
     "Un fallo en el manejador de señales de sshd puede derivar en ejecución remota de código sin autenticación en sistemas Linux con glibc.",
     "Actualizar a OpenSSH 9.8p1 o fijar LoginGraceTime en 0 como medida temporal.",
     D(2024, 7, 1)),
    ("CVE-2023-4863", "Desbordamiento de búfer en libwebp", "alta", "8.8",
     "Estaciones del equipo con navegadores basados en Chromium", "mitigada",
     "Una imagen WebP manipulada provoca una escritura fuera de límites al decodificarse y puede ejecutar código.",
     "Actualizar el navegador y toda aplicación que empaquete libwebp anterior a 1.3.2.",
     D(2023, 9, 12)),
    ("CVE-2022-0185", "Desbordamiento en el kernel de Linux (legacy_parse_param)", "alta", "8.4",
     "Nodos worker con espacios de nombres de usuario habilitados", "abierta",
     "Un proceso sin privilegios dentro de un contenedor puede provocar una escritura fuera de límites y escapar al host.",
     "Deshabilitar los espacios de nombres de usuario sin privilegios y actualizar el kernel.",
     D(2022, 1, 18)),
    ("CVE-2022-0847", "Dirty Pipe: sobrescritura de archivos de solo lectura", "alta", "7.8",
     "Estaciones de análisis Ubuntu 20.04 (kernel 5.13)", "mitigada",
     "Un usuario local puede sobrescribir datos de archivos que solo debería leer y escalar a root.",
     "Actualizar el kernel a una versión corregida (5.16.11, 5.15.25 o 5.10.102) y reiniciar.",
     D(2022, 3, 10)),
    ("CVE-2021-3156", "Baron Samedit: desbordamiento de búfer en sudo", "alta", "7.8",
     "Servidores de aplicaciones CentOS 7", "mitigada",
     "Un manejo incorrecto de las barras invertidas en sudoedit permite que cualquier usuario local obtenga privilegios de root.",
     "Actualizar sudo a 1.9.5p2 o superior.",
     D(2021, 1, 26)),
    ("CVE-2023-44487", "Ataque HTTP/2 Rapid Reset", "alta", "7.5",
     "Balanceador nginx 1.24 frente al catálogo", "mitigada",
     "El envío rápido de solicitudes y cancelaciones sobre un mismo flujo agota los recursos del servidor y produce denegación de servicio.",
     "Actualizar nginx, limitar los flujos concurrentes por conexión y aplicar límites de tasa en el borde.",
     D(2023, 10, 10)),
    ("CVE-2023-48795", "Terrapin: recorte de mensajes en el handshake SSH", "media", "5.9",
     "Conexiones SSH entre bastión y nodos", "abierta",
     "Un atacante en medio del canal puede eliminar mensajes iniciales del handshake y degradar la protección de la sesión.",
     "Actualizar clientes y servidores SSH y deshabilitar ChaCha20-Poly1305 y los modos CBC con ETM mientras tanto.",
     D(2023, 12, 18)),
    ("CVE-2022-40897", "Denegación de servicio por expresión regular en setuptools", "media", "5.9",
     "Etapa de construcción de las imágenes Docker", "abierta",
     "Un HTML manipulado en un índice de paquetes provoca consumo excesivo de CPU en package_index.",
     "Actualizar setuptools a 65.5.1 o superior y fijar las versiones en requirements.txt.",
     D(2022, 12, 23)),
    ("CVE-2023-5678", "Cálculo lento de claves Diffie-Hellman en OpenSSL", "media", "5.3",
     "Imágenes python:3.11-slim con OpenSSL 3.0", "mitigando",
     "Verificar claves o parámetros DH excesivamente largos consume mucha CPU y puede producir denegación de servicio.",
     "Actualizar OpenSSL a 3.0.13 y rechazar parámetros DH de origen no confiable.",
     D(2023, 11, 6)),
    ("CVE-2023-29409", "Verificación costosa de claves RSA grandes en crypto/tls de Go", "media", "5.3",
     "Herramientas internas escritas en Go 1.20", "abierta",
     "Un cliente TLS puede verse forzado a verificar certificados con claves RSA muy grandes y agotar la CPU.",
     "Compilar con Go 1.20.7 o 1.19.12 y limitar el tamaño de clave aceptado.",
     D(2023, 8, 2)),
    ("CVE-2023-4016", "Desbordamiento de búfer en ps de procps-ng", "baja", "3.3",
     "Utilidades de diagnóstico en contenedores Debian", "mitigada",
     "El comando ps puede fallar al procesar un identificador manipulado, con impacto limitado a denegación de servicio local.",
     "Actualizar procps-ng en la imagen base.",
     D(2023, 8, 2)),
]


def cargar(apps, schema_editor):
    Vulnerabilidad = apps.get_model("catalog", "Vulnerabilidad")
    for cve, titulo, severidad, cvss, sistema, estado, descripcion, mitigacion, fecha in DATOS:
        Vulnerabilidad.objects.update_or_create(
            cve=cve,
            defaults={
                "titulo": titulo,
                "severidad": severidad,
                "cvss": Decimal(cvss),
                "sistema_afectado": sistema,
                "estado": estado,
                "descripcion": descripcion,
                "mitigacion": mitigacion,
                "fecha_publicacion": fecha,
            },
        )


def quitar(apps, schema_editor):
    Vulnerabilidad = apps.get_model("catalog", "Vulnerabilidad")
    Vulnerabilidad.objects.filter(cve__in=[f[0] for f in DATOS]).delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]

    operations = [migrations.RunPython(cargar, quitar)]
