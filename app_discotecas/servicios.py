from decimal import Decimal

from django.db.models import Avg, Count, DecimalField, IntegerField, OuterRef, Subquery, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from app_eventos.models import Evento
from app_promociones.models import Promocion
from app_resenas.models import Resena, VisitaDiscoteca

from .models import Discoteca


def anotar_metricas_discotecas(queryset):
    ahora = timezone.now()

    sub_visitas = (
        VisitaDiscoteca.objects.filter(discoteca=OuterRef("pk"))
        .values("discoteca")
        .annotate(total=Count("id_visita"))
        .values("total")
    )
    sub_resenas = (
        Resena.objects.filter(discoteca=OuterRef("pk"))
        .values("discoteca")
        .annotate(total=Count("id_resena"))
        .values("total")
    )
    sub_promedio = (
        Resena.objects.filter(discoteca=OuterRef("pk"))
        .values("discoteca")
        .annotate(promedio=Avg("puntuacion_estrellas"))
        .values("promedio")
    )
    sub_eventos = (
        Evento.objects.filter(discoteca=OuterRef("pk"))
        .values("discoteca")
        .annotate(total=Count("id_evento"))
        .values("total")
    )
    sub_promociones = (
        Promocion.objects.filter(discoteca=OuterRef("pk"))
        .values("discoteca")
        .annotate(total=Count("id_promocion"))
        .values("total")
    )
    sub_eventos_vigentes = (
        Evento.objects.filter(
            discoteca=OuterRef("pk"),
            fecha_hora_inicio__lte=ahora,
            fecha_hora_fin__gte=ahora,
        )
        .values("discoteca")
        .annotate(total=Count("id_evento"))
        .values("total")
    )
    sub_promociones_vigentes = (
        Promocion.objects.filter(
            discoteca=OuterRef("pk"),
            fecha_hora_inicio__lte=ahora,
            fecha_hora_fin__gte=ahora,
        )
        .values("discoteca")
        .annotate(total=Count("id_promocion"))
        .values("total")
    )

    return queryset.annotate(
        total_visitas=Coalesce(Subquery(sub_visitas, output_field=IntegerField()), Value(0)),
        total_resenas=Coalesce(Subquery(sub_resenas, output_field=IntegerField()), Value(0)),
        promedio_calificacion=Coalesce(
            Subquery(sub_promedio, output_field=DecimalField(max_digits=4, decimal_places=2)),
            Value(Decimal("0.00")),
        ),
        total_eventos=Coalesce(Subquery(sub_eventos, output_field=IntegerField()), Value(0)),
        total_promociones=Coalesce(Subquery(sub_promociones, output_field=IntegerField()), Value(0)),
        eventos_vigentes=Coalesce(Subquery(sub_eventos_vigentes, output_field=IntegerField()), Value(0)),
        promociones_vigentes=Coalesce(
            Subquery(sub_promociones_vigentes, output_field=IntegerField()),
            Value(0),
        ),
    )


def obtener_discotecas_publicas():
    queryset = (
        Discoteca.objects.select_related("dueno", "configuracion")
        .prefetch_related("generos_musicales", "multimedia")
        .all()
    )
    return anotar_metricas_discotecas(queryset)


def _tokens_catalogo_libre(valor):
    if isinstance(valor, Discoteca):
        items = valor.bebidas_lista
    else:
        items = Discoteca._parsear_lista_texto(valor, limite=12)
    return {str(item).strip().lower() for item in items if str(item).strip()}


def registrar_visita_discoteca(request, discoteca):
    hoy = timezone.localdate().isoformat()
    historial = request.session.get("visitas_discoteca", {})
    clave = str(discoteca.pk)

    if historial.get(clave) == hoy:
        return False

    VisitaDiscoteca.objects.create(discoteca=discoteca)
    historial[clave] = hoy
    request.session["visitas_discoteca"] = historial
    request.session.modified = True
    return True


def obtener_recomendaciones(discoteca_base=None, filtros=None, limite=4):
    filtros = filtros or {}
    recomendaciones = []

    queryset = obtener_discotecas_publicas()
    if discoteca_base:
        queryset = queryset.exclude(pk=discoteca_base.pk)

    generos_base = set()
    tipos_base = set()

    if discoteca_base:
        ciudad_base = discoteca_base.ciudad
        zona_base = discoteca_base.zona
        precio_base = discoteca_base.precio_entrada
        generos_base = set(discoteca_base.generos_musicales.values_list("id_genero_musical", flat=True))
        tipos_base = _tokens_catalogo_libre(discoteca_base)
    else:
        ciudad_base = filtros.get("ciudad") or ""
        zona_base = filtros.get("zona") or ""
        precio_base = filtros.get("precio_maximo")
        genero = filtros.get("genero")
        tipo_bebida = filtros.get("tipo_bebida")
        if genero:
            generos_base = {genero.id_genero_musical}
        if tipo_bebida:
            tipos_base = _tokens_catalogo_libre(tipo_bebida)

    for discoteca in queryset:
        puntaje = 0
        generos_discoteca = set(discoteca.generos_musicales.values_list("id_genero_musical", flat=True))
        tipos_discoteca = _tokens_catalogo_libre(discoteca)

        if ciudad_base and discoteca.ciudad == ciudad_base:
            puntaje += 3
        if zona_base and discoteca.zona == zona_base:
            puntaje += 2
        if generos_base and generos_base.intersection(generos_discoteca):
            puntaje += 3
        if tipos_base and tipos_discoteca and any(
            base in bebida or bebida in base for base in tipos_base for bebida in tipos_discoteca
        ):
            puntaje += 2

        if precio_base is not None and discoteca.precio_entrada is not None:
            diferencia = abs(discoteca.precio_entrada - precio_base)
            if diferencia <= Decimal("10.00"):
                puntaje += 2
            elif diferencia <= Decimal("20.00"):
                puntaje += 1

        if discoteca.total_visitas >= 20:
            puntaje += 3
        elif discoteca.total_visitas >= 5:
            puntaje += 2
        elif discoteca.total_visitas > 0:
            puntaje += 1

        if discoteca.eventos_vigentes > 0:
            puntaje += 2
        if discoteca.promociones_vigentes > 0:
            puntaje += 2
        if discoteca.promedio_calificacion and discoteca.promedio_calificacion >= 4:
            puntaje += 1

        recomendaciones.append((puntaje, discoteca))

    recomendaciones.sort(key=lambda item: (item[0], item[1].total_visitas, item[1].promedio_calificacion), reverse=True)
    return [discoteca for _, discoteca in recomendaciones[:limite]]
