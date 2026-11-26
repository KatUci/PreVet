from django.db import migrations
from django.utils import timezone


def crear(apps, schema_editor):
    """La clínica parte con su prueba gratis de 30 días desde hoy."""
    Suscripcion = apps.get_model('core', 'Suscripcion')
    if not Suscripcion.objects.exists():
        Suscripcion.objects.create(inicio_prueba=timezone.localdate())


class Migration(migrations.Migration):

    dependencies = [('core', '0001_suscripcion')]

    operations = [migrations.RunPython(crear, migrations.RunPython.noop)]
