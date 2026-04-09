# Generated manually for WASO LA NOCHE

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("app_discotecas", "0003_discoteca_bebidas_ofrecidas"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="discoteca",
            name="tipos_bebida",
        ),
        migrations.DeleteModel(
            name="DiscotecaTipoBebida",
        ),
        migrations.DeleteModel(
            name="TipoBebida",
        ),
    ]
