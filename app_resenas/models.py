from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from app_discotecas.models import Discoteca


class Resena(models.Model):
    id_resena = models.AutoField(primary_key=True)
    discoteca = models.ForeignKey(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        related_name="resenas",
    )
    apodo_visitante = models.CharField(max_length=80)
    puntuacion_estrellas = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario_resena = models.TextField()
    fecha_resena = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "resenas"
        ordering = ["-fecha_resena"]

    def __str__(self):
        return f"{self.apodo_visitante} - {self.discoteca.nombre_discoteca}"


class VisitaDiscoteca(models.Model):
    id_visita = models.AutoField(primary_key=True)
    discoteca = models.ForeignKey(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        related_name="visitas",
    )
    fecha_visita = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "visitas_discoteca"
        ordering = ["-fecha_visita"]

