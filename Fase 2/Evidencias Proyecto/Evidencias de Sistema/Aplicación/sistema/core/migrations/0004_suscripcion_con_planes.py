from django.db import migrations, models


def a_planes(apps, schema_editor):
    """La suscripción tenía un solo plan de $34.990: corresponde al plan Básico."""
    Suscripcion = apps.get_model('core', 'Suscripcion')
    Suscripcion.objects.exclude(plan__in=['basico', 'profesional', 'plus']).update(plan='basico')


class Migration(migrations.Migration):

    dependencies = [('core', '0003_solicitudes_de_planes')]

    operations = [
        migrations.RunPython(a_planes, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='suscripcion',
            name='plan',
            field=models.CharField(choices=[('basico', 'Básico'), ('profesional', 'Profesional'), ('plus', 'Clínica Plus')],
                                   default='basico', max_length=20),
        ),
    ]
