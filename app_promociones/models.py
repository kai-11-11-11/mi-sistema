from django.db import models

from app_discotecas.models import Discoteca


class Promocion(models.Model):
    id_promocion = models.AutoField(primary_key=True)
    discoteca = models.ForeignKey(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        related_name="promociones",
    )
    titulo_promocion = models.CharField(max_length=150)
    descripcion_promocion = models.TextField(blank=True)
    fecha_hora_inicio = models.DateTimeField()
    fecha_hora_fin = models.DateTimeField()
    url_imagen_promocion = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "promociones"
        ordering = ["-fecha_hora_inicio"]

    def __str__(self):
        return self.titulo_promocion

