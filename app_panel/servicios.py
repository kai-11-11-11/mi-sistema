from django.shortcuts import get_object_or_404

from app_discotecas.models import ConfiguracionPaginaDiscoteca, Discoteca
from app_discotecas.servicios import anotar_metricas_discotecas
from app_eventos.models import Evento
from app_promociones.models import Promocion


def obtener_discoteca_del_dueno(dueno, id_discoteca):
    return get_object_or_404(
        Discoteca.objects.select_related("configuracion", "dueno").prefetch_related(
            "generos_musicales",
            "multimedia",
        ),
        pk=id_discoteca,
        dueno=dueno,
    )


def obtener_evento_de_discoteca(discoteca, id_evento):
    return get_object_or_404(Evento, pk=id_evento, discoteca=discoteca)


def obtener_promocion_de_discoteca(discoteca, id_promocion):
    return get_object_or_404(Promocion, pk=id_promocion, discoteca=discoteca)


def obtener_multimedia_de_discoteca(discoteca, id_multimedia):
    return get_object_or_404(discoteca.multimedia.all(), pk=id_multimedia)


def asegurar_configuracion(discoteca):
    configuracion, _ = ConfiguracionPaginaDiscoteca.objects.get_or_create(discoteca=discoteca)
    return configuracion


def obtener_resumen_dueno(dueno):
    discotecas = anotar_metricas_discotecas(
        Discoteca.objects.filter(dueno=dueno).select_related("configuracion").prefetch_related(
            "generos_musicales",
            "multimedia",
        )
    )
    ranking = discotecas.order_by("-total_visitas", "nombre_discoteca")

    return {
        "total_discotecas": discotecas.count(),
        "discotecas_con_metricas": discotecas,
        "ranking": ranking,
        "discoteca_mas_visitada": ranking.first(),
    }
