from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ConfiguracionPaginaDiscoteca, Discoteca


@receiver(post_save, sender=Discoteca)
def crear_configuracion_predeterminada(sender, instance, created, **kwargs):
    if created:
        ConfiguracionPaginaDiscoteca.objects.get_or_create(discoteca=instance)

