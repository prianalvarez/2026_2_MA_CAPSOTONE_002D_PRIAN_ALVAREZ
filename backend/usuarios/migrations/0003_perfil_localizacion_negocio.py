from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('lugares', '0003_evento_organizacion'),
        ('usuarios', '0002_perfil_rut_negocio_alter_perfil_tipo_usuario'),
    ]

    operations = [
        migrations.AddField(
            model_name='perfil',
            name='categoria_negocio',
            field=models.CharField(
                blank=True,
                default='Organización local',
                max_length=100
            ),
        ),
        migrations.AddField(
            model_name='perfil',
            name='descripcion_negocio',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='perfil',
            name='direccion_negocio',
            field=models.CharField(
                blank=True,
                max_length=200
            ),
        ),
        migrations.AddField(
            model_name='perfil',
            name='lugar_negocio',
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='perfil_organizacion',
                to='lugares.lugar'
            ),
        ),
    ]
