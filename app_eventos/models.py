from django.core.validators import MinValueValidator
from django.db import models

from app_discotecas.models import Discoteca


class Evento(models.Model):
    id_evento = models.AutoField(primary_key=True)
    discoteca = models.ForeignKey(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        related_name="eventos",
    )
    titulo_evento = models.CharField(max_length=150)
    descripcion_evento = models.TextField(blank=True)
    fecha_hora_inicio = models.DateTimeField()
    fecha_hora_fin = models.DateTimeField()
    artista_invitado = models.CharField(max_length=120, blank=True)
    precio_evento = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    url_imagen_evento = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "eventos"
        ordering = ["-fecha_hora_inicio"]

    def __str__(self):
        return self.titulo_evento

