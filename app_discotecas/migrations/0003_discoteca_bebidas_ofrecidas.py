# Generated manually for WASO LA NOCHE

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("app_discotecas", "0002_discoteca_encuadre_logo"),
    ]

    operations = [
        migrations.AddField(
            model_name="discoteca",
            name="bebidas_ofrecidas",
            field=models.TextField(blank=True),
        ),
    ]
