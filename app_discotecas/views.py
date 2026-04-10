from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from config.recursos import construir_url_embed_google_maps, construir_url_google_maps

from app_eventos.models import Evento
from app_promociones.models import Promocion
from app_resenas.forms import ResenaForm
from app_resenas.models import Resena

from .catalogos_visuales import construir_tarjetas_catalogo, construir_tarjetas_libres
from .forms import FiltroDiscotecaForm
from .models import ConfiguracionPaginaDiscoteca, Discoteca
from .servicios import obtener_discotecas_publicas, obtener_recomendaciones, registrar_visita_discoteca


def inicio_publico(request):
    discotecas_publicas = obtener_discotecas_publicas()
    discotecas_destacadas = discotecas_publicas.order_by("-total_visitas", "-promedio_calificacion")[:6]
    discoteca_estrella = discotecas_publicas.order_by("-total_visitas", "-promedio_calificacion").first()
    ahora = timezone.now()
    eventos_destacados = Evento.objects.select_related("discoteca").filter(fecha_hora_fin__gte=ahora).order_by(
        "fecha_hora_inicio"
    )[:4]
    promociones_destacadas = Promocion.objects.select_related("discoteca").filter(
        fecha_hora_fin__gte=ahora
    ).order_by("fecha_hora_inicio")[:4]

    ciudades_radar = (
        Discoteca.objects.exclude(ciudad="")
        .values("ciudad")
        .annotate(total=Count("id_discoteca"))
        .order_by("-total", "ciudad")[:5]
    )

    contexto = {
        "discotecas_destacadas": discotecas_destacadas,
        "discoteca_estrella": discoteca_estrella,
        "eventos_destacados": eventos_destacados,
        "promociones_destacadas": promociones_destacadas,
        "recomendaciones": obtener_recomendaciones(limite=4),
        "total_discotecas_publicas": discotecas_publicas.count(),
        "total_eventos_activos": Evento.objects.filter(fecha_hora_fin__gte=ahora).count(),
        "total_promociones_activas": Promocion.objects.filter(fecha_hora_fin__gte=ahora).count(),
        "total_resenas_publicas": Resena.objects.count(),
        "ciudades_radar": ciudades_radar,
    }
    return render(request, "publico/inicio.html", contexto)


def lista_discotecas(request):
    formulario = FiltroDiscotecaForm(request.GET or None)
    discotecas_base = obtener_discotecas_publicas()
    discotecas = discotecas_base

    filtros_para_recomendacion = {}
    resumen_filtros = []
    if formulario.is_valid():
        q = formulario.cleaned_data.get("q")
        ciudad = formulario.cleaned_data.get("ciudad")
        zona = formulario.cleaned_data.get("zona")
        genero = formulario.cleaned_data.get("genero")
        tipo_bebida = formulario.cleaned_data.get("tipo_bebida")
        precio_maximo = formulario.cleaned_data.get("precio_maximo")
        ordenar = formulario.cleaned_data.get("ordenar")

        if q:
            discotecas = discotecas.filter(
                Q(nombre_discoteca__icontains=q)
                | Q(descripcion__icontains=q)
                | Q(bebidas_ofrecidas__icontains=q)
            )
            resumen_filtros.append({"etiqueta": "Busqueda", "valor": q})
        if ciudad:
            discotecas = discotecas.filter(ciudad=ciudad)
            resumen_filtros.append({"etiqueta": "Ciudad", "valor": ciudad})
        if zona:
            discotecas = discotecas.filter(zona=zona)
            resumen_filtros.append({"etiqueta": "Zona", "valor": zona})
        if genero:
            discotecas = discotecas.filter(generos_musicales=genero)
            resumen_filtros.append({"etiqueta": "Genero", "valor": genero.nombre_genero})
        if tipo_bebida:
            discotecas = discotecas.filter(bebidas_ofrecidas__icontains=tipo_bebida)
            resumen_filtros.append({"etiqueta": "Bebida", "valor": tipo_bebida})
        if precio_maximo is not None:
            discotecas = discotecas.filter(Q(precio_entrada__lte=precio_maximo) | Q(precio_entrada__isnull=True))
            resumen_filtros.append({"etiqueta": "Entrada maxima", "valor": f"Bs {precio_maximo}"})

        if ordenar == "popularidad":
            discotecas = discotecas.order_by("-total_visitas", "nombre_discoteca")
            resumen_filtros.append({"etiqueta": "Orden", "valor": "Popularidad"})
        elif ordenar == "precio_menor":
            discotecas = discotecas.order_by("precio_entrada", "nombre_discoteca")
            resumen_filtros.append({"etiqueta": "Orden", "valor": "Precio menor"})
        elif ordenar == "precio_mayor":
            discotecas = discotecas.order_by("-precio_entrada", "nombre_discoteca")
            resumen_filtros.append({"etiqueta": "Orden", "valor": "Precio mayor"})
        else:
            discotecas = discotecas.order_by("nombre_discoteca")

        filtros_para_recomendacion = {
            "ciudad": ciudad,
            "zona": zona,
            "genero": genero,
            "tipo_bebida": tipo_bebida,
            "precio_maximo": precio_maximo,
        }
    else:
        discotecas = discotecas.order_by("nombre_discoteca")

    discotecas_resultado = discotecas.distinct()
    destacadas_catalogo = list(discotecas_resultado.order_by("-total_visitas", "-promedio_calificacion")[:3])
    ciudades_destacadas = (
        Discoteca.objects.exclude(ciudad="")
        .values("ciudad")
        .annotate(total=Count("id_discoteca"))
        .order_by("-total", "ciudad")[:6]
    )

    contexto = {
        "formulario": formulario,
        "discotecas": discotecas_resultado,
        "recomendaciones": obtener_recomendaciones(filtros=filtros_para_recomendacion, limite=4),
        "destacadas_catalogo": destacadas_catalogo,
        "mejor_resultado": destacadas_catalogo[0] if destacadas_catalogo else None,
        "ciudades_destacadas": ciudades_destacadas,
        "resumen_filtros": resumen_filtros,
        "hay_filtros_activos": bool(resumen_filtros),
        "total_discotecas_catalogo": discotecas_base.count(),
    }
    return render(request, "publico/lista_discotecas.html", contexto)


def detalle_discoteca_publica(request, id_discoteca):
    discoteca = get_object_or_404(
        obtener_discotecas_publicas().prefetch_related(
            "eventos",
            "promociones",
            "resenas",
            "multimedia",
            "generos_musicales",
            "catalogo_imagenes",
        ),
        pk=id_discoteca,
    )
    registrar_visita_discoteca(request, discoteca)

    ahora = timezone.now()
    configuracion, _ = ConfiguracionPaginaDiscoteca.objects.get_or_create(discoteca=discoteca)
    eventos = discoteca.eventos.filter(fecha_hora_fin__gte=ahora).order_by("fecha_hora_inicio")
    promociones = discoteca.promociones.filter(fecha_hora_fin__gte=ahora).order_by("fecha_hora_inicio")
    multimedia_qs = discoteca.multimedia.all()
    multimedia = list(multimedia_qs)
    portada = next((item for item in multimedia if item.es_portada), None) or (multimedia[0] if multimedia else None)
    multimedia_ordenada = []
    if portada:
        multimedia_ordenada.append(portada)
        multimedia_ordenada.extend(item for item in multimedia if item.id_multimedia != portada.id_multimedia)
    resenas = Resena.objects.filter(discoteca=discoteca).order_by("-fecha_resena")
    url_google_maps = construir_url_google_maps(
        discoteca.nombre_discoteca,
        discoteca.direccion,
        discoteca.zona,
        discoteca.ciudad,
        latitud=discoteca.latitud,
        longitud=discoteca.longitud,
    )
    url_embed_google_maps = construir_url_embed_google_maps(
        discoteca.nombre_discoteca,
        discoteca.direccion,
        discoteca.zona,
        discoteca.ciudad,
        latitud=discoteca.latitud,
        longitud=discoteca.longitud,
    )

    contexto = {
        "discoteca": discoteca,
        "configuracion": configuracion,
        "eventos": eventos,
        "promociones": promociones,
        "multimedia": multimedia_ordenada,
        "portada": portada,
        "total_multimedia": len(multimedia_ordenada),
        "multimedia_destacada": portada,
        "multimedia_secundaria": multimedia_ordenada[1:4] if portada else multimedia_ordenada[:3],
        "catalogo_imagenes": discoteca.catalogo_imagenes.all(),
        "resenas": resenas,
        "formulario_resena": ResenaForm(),
        "recomendaciones": obtener_recomendaciones(discoteca_base=discoteca, limite=4),
        "url_google_maps": url_google_maps,
        "url_embed_google_maps": url_embed_google_maps,
        "generos_visual": construir_tarjetas_catalogo(discoteca.generos_musicales.all(), "genero"),
        "bebidas_visual": construir_tarjetas_libres(discoteca.bebidas_lista, "bebida"),
        "resumen_visita": construir_resumen_visita(discoteca, url_google_maps),
    }
    return render(request, "publico/detalle_discoteca.html", contexto)


def registrar_resena_publica(request, id_discoteca):
    discoteca = get_object_or_404(Discoteca, pk=id_discoteca)
    formulario = ResenaForm(request.POST or None)

    if request.method == "POST" and formulario.is_valid():
        resena = formulario.save(commit=False)
        resena.discoteca = discoteca
        resena.save()
        messages.success(request, "Gracias por dejar tu reseña.")
    else:
        messages.error(request, "No se pudo registrar la reseña. Revisa los datos ingresados.")

    return redirect("publico:detalle_discoteca", id_discoteca=id_discoteca)


def construir_resumen_visita(discoteca, url_google_maps):
    resumen = []

    if discoteca.eventos_vigentes:
        resumen.append(
            {
                "titulo": f"{discoteca.eventos_vigentes} evento{'s' if discoteca.eventos_vigentes != 1 else ''} vigente{'s' if discoteca.eventos_vigentes != 1 else ''}",
                "descripcion": "Hay movimiento activo en agenda para visitar con un plan mas claro.",
            }
        )
    if discoteca.promociones_vigentes:
        resumen.append(
            {
                "titulo": f"{discoteca.promociones_vigentes} promocion{'es' if discoteca.promociones_vigentes != 1 else ''} activa{'s' if discoteca.promociones_vigentes != 1 else ''}",
                "descripcion": "La pagina ya destaca oportunidades reales que el visitante puede aprovechar.",
            }
        )
    if discoteca.whatsapp_enlace:
        resumen.append(
            {
                "titulo": "Contacto directo",
                "descripcion": "Se puede escribir por WhatsApp sin buscar el numero manualmente.",
            }
        )
    if url_google_maps:
        resumen.append(
            {
                "titulo": "Llegada guiada",
                "descripcion": "La ubicacion se abre directo en Google Maps para decidir mas rapido.",
            }
        )
    if discoteca.total_visitas:
        resumen.append(
            {
                "titulo": f"{discoteca.total_visitas} visita{'s' if discoteca.total_visitas != 1 else ''} registradas",
                "descripcion": "Sirve como senal de interes y movimiento dentro de la plataforma.",
            }
        )

    return resumen[:4]
