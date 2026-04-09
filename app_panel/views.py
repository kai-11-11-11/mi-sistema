from django.contrib import messages
from django.db.models import Avg, Count
from django.shortcuts import redirect, render
from django.urls import reverse

from config.decoradores import dueno_requerido

from app_discotecas.catalogos_visuales import (
    clasificar_opciones_catalogo,
    construir_opciones_catalogo,
    construir_tarjetas_catalogo,
    construir_tarjetas_libres,
)
from app_discotecas.forms import (
    ConfiguracionPaginaDiscotecaForm,
    DiscotecaForm,
    GestionarGenerosForm,
    GestionarTiposBebidaForm,
    MultimediaDiscotecaForm,
    NuevoGeneroCatalogoForm,
)
from app_discotecas.models import Discoteca, GeneroMusical
from app_eventos.forms import EventoForm
from app_promociones.forms import PromocionForm

from .forms import ConfirmacionEliminacionDiscotecaForm
from .servicios import (
    asegurar_configuracion,
    obtener_discoteca_del_dueno,
    obtener_evento_de_discoteca,
    obtener_multimedia_de_discoteca,
    obtener_promocion_de_discoteca,
    obtener_resumen_dueno,
)


@dueno_requerido
def dashboard_dueno(request):
    resumen = obtener_resumen_dueno(request.dueno_autenticado)
    return render(request, "panel/dashboard.html", resumen)


@dueno_requerido
def listar_discotecas_dueno(request):
    discotecas = (
        Discoteca.objects.filter(dueno=request.dueno_autenticado)
        .annotate(
            total_eventos=Count("eventos", distinct=True),
            total_promociones=Count("promociones", distinct=True),
            total_multimedia=Count("multimedia", distinct=True),
            total_resenas=Count("resenas", distinct=True),
            total_visitas=Count("visitas", distinct=True),
        )
        .order_by("nombre_discoteca")
    )
    return render(request, "panel/mis_discotecas.html", {"discotecas": discotecas})


@dueno_requerido
def crear_discoteca(request):
    formulario = DiscotecaForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and formulario.is_valid():
        discoteca = formulario.save(commit=False)
        discoteca.dueno = request.dueno_autenticado
        discoteca.save()
        messages.success(request, "La discoteca fue creada correctamente.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(request, "panel/form_discoteca.html", {"formulario": formulario, "titulo": "Nueva discoteca"})


@dueno_requerido
def editar_discoteca(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    formulario = DiscotecaForm(request.POST or None, request.FILES or None, instance=discoteca)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "La informacion de la discoteca fue actualizada.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/form_discoteca.html",
        {"formulario": formulario, "titulo": f"Editar {discoteca.nombre_discoteca}", "discoteca": discoteca},
    )


@dueno_requerido
def eliminar_discoteca(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    formulario = ConfirmacionEliminacionDiscotecaForm(
        request.POST or None,
        nombre_esperado=discoteca.nombre_discoteca,
    )

    if request.method == "POST":
        if formulario.is_valid():
            discoteca.delete()
            messages.success(request, "La discoteca fue eliminada correctamente.")
            return redirect("panel:mis_discotecas")
        messages.error(request, "La confirmacion no coincide. Revisa el nombre antes de eliminar.")

    impacto_eliminacion = [
        {"etiqueta": "Eventos", "cantidad": discoteca.eventos.count()},
        {"etiqueta": "Promociones", "cantidad": discoteca.promociones.count()},
        {"etiqueta": "Multimedia", "cantidad": discoteca.multimedia.count()},
        {"etiqueta": "Resenas", "cantidad": discoteca.resenas.count()},
        {"etiqueta": "Visitas", "cantidad": discoteca.visitas.count()},
    ]
    return render(
        request,
        "panel/confirmar_eliminacion.html",
        {
            "objeto": discoteca,
            "tipo_objeto": "discoteca",
            "titulo_confirmacion": "Eliminar discoteca de forma permanente",
            "mensaje_confirmacion": "Esta accion borrara tambien todo el contenido asociado a la pagina publica.",
            "impacto_eliminacion": impacto_eliminacion,
            "formulario_confirmacion": formulario,
            "texto_confirmacion": discoteca.nombre_discoteca,
            "url_cancelar": reverse("panel:detalle_discoteca", kwargs={"id_discoteca": discoteca.pk}),
        },
    )


@dueno_requerido
def detalle_discoteca_panel(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    configuracion = asegurar_configuracion(discoteca)
    contexto = {
        "discoteca": discoteca,
        "configuracion": configuracion,
        "eventos": discoteca.eventos.all(),
        "promociones": discoteca.promociones.all(),
        "multimedia": discoteca.multimedia.all(),
        "total_resenas": discoteca.resenas.count(),
        "total_visitas": discoteca.visitas.count(),
        "promedio_estrellas": discoteca.resenas.aggregate(promedio=Avg("puntuacion_estrellas")).get("promedio"),
        "generos_visual": construir_tarjetas_catalogo(discoteca.generos_musicales.all(), "genero"),
        "bebidas_visual": construir_tarjetas_libres(discoteca.bebidas_lista, "bebida"),
    }
    return render(request, "panel/detalle_discoteca_panel.html", contexto)


@dueno_requerido
def editar_configuracion_discoteca(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    configuracion = asegurar_configuracion(discoteca)
    formulario = ConfiguracionPaginaDiscotecaForm(request.POST or None, instance=configuracion)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "La personalizacion publica fue actualizada.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/form_configuracion.html",
        {"discoteca": discoteca, "formulario": formulario, "configuracion": configuracion},
    )


@dueno_requerido
def editar_generos_discoteca(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    seleccion_actual = list(discoteca.generos_musicales.all())
    formulario_nuevo = NuevoGeneroCatalogoForm(prefix="nuevo")

    if request.method == "POST" and request.POST.get("accion") == "crear_catalogo":
        formulario = GestionarGenerosForm(initial={"generos_musicales": seleccion_actual})
        formulario_nuevo = NuevoGeneroCatalogoForm(request.POST, prefix="nuevo")
        if formulario_nuevo.is_valid():
            nombre = formulario_nuevo.cleaned_data["nombre_genero"]
            genero = GeneroMusical.objects.filter(nombre_genero__iexact=nombre).first()
            creado = False
            if genero is None:
                genero = GeneroMusical.objects.create(nombre_genero=nombre)
                creado = True
            discoteca.generos_musicales.add(genero)
            messages.success(
                request,
                "Se agrego y selecciono un nuevo genero musical."
                if creado
                else "Ese genero ya existia en el catalogo y fue seleccionado para tu discoteca.",
            )
            return redirect("panel:generos_discoteca", id_discoteca=discoteca.pk)
        seleccionados = [item.pk for item in seleccion_actual]
    else:
        formulario = GestionarGenerosForm(
            request.POST or None,
            initial={"generos_musicales": seleccion_actual},
        )
        seleccionados = request.POST.getlist("generos_musicales") if request.method == "POST" else [
            item.pk for item in seleccion_actual
        ]
        if request.method == "POST" and formulario.is_valid():
            discoteca.generos_musicales.set(formulario.cleaned_data["generos_musicales"])
            messages.success(request, "Los generos musicales fueron actualizados.")
            return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)

    opciones_catalogo = construir_opciones_catalogo(
        formulario.fields["generos_musicales"].queryset,
        seleccionados,
        "genero",
        "generos_musicales",
    )
    opciones_destacadas, opciones_abiertas = clasificar_opciones_catalogo(opciones_catalogo)
    return render(
        request,
        "panel/form_generos.html",
        {
            "discoteca": discoteca,
            "formulario": formulario,
            "formulario_nuevo": formulario_nuevo,
            "opciones_destacadas": opciones_destacadas,
            "opciones_abiertas": opciones_abiertas,
            "opciones_catalogo": opciones_catalogo,
            "total_opciones": len(opciones_catalogo),
            "total_seleccionadas": sum(1 for opcion in opciones_catalogo if opcion["seleccionado"]),
        },
    )


@dueno_requerido
def editar_tipos_bebida_discoteca(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    formulario = GestionarTiposBebidaForm(
        request.POST or None,
        initial={"bebidas_ofrecidas": discoteca.bebidas_ofrecidas},
    )

    if request.method == "POST" and formulario.is_valid():
        discoteca.bebidas_ofrecidas = formulario.cleaned_data["bebidas_ofrecidas"]
        discoteca.save(update_fields=["bebidas_ofrecidas"])
        messages.success(request, "La informacion de barra y bebidas fue actualizada.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)

    return render(
        request,
        "panel/form_tipos_bebida.html",
        {
            "discoteca": discoteca,
            "formulario": formulario,
            "bebidas_visual": construir_tarjetas_libres(discoteca.bebidas_lista, "bebida"),
        },
    )


@dueno_requerido
def crear_evento(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    formulario = EventoForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and formulario.is_valid():
        evento = formulario.save(commit=False)
        evento.discoteca = discoteca
        evento.save()
        messages.success(request, "El evento fue registrado correctamente.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(request, "panel/form_evento.html", {"discoteca": discoteca, "formulario": formulario})


@dueno_requerido
def editar_evento(request, id_discoteca, id_evento):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    evento = obtener_evento_de_discoteca(discoteca, id_evento)
    formulario = EventoForm(request.POST or None, request.FILES or None, instance=evento)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "El evento fue actualizado correctamente.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/form_evento.html",
        {"discoteca": discoteca, "formulario": formulario, "evento": evento},
    )


@dueno_requerido
def eliminar_evento(request, id_discoteca, id_evento):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    evento = obtener_evento_de_discoteca(discoteca, id_evento)
    if request.method == "POST":
        evento.delete()
        messages.success(request, "El evento fue eliminado.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/confirmar_eliminacion.html",
        {
            "objeto": evento,
            "tipo_objeto": "evento",
            "titulo_confirmacion": "Eliminar evento",
            "mensaje_confirmacion": "El evento dejara de mostrarse en la pagina publica de la discoteca.",
            "url_cancelar": reverse("panel:detalle_discoteca", kwargs={"id_discoteca": discoteca.pk}),
        },
    )


@dueno_requerido
def crear_promocion(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    formulario = PromocionForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and formulario.is_valid():
        promocion = formulario.save(commit=False)
        promocion.discoteca = discoteca
        promocion.save()
        messages.success(request, "La promocion fue registrada correctamente.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(request, "panel/form_promocion.html", {"discoteca": discoteca, "formulario": formulario})


@dueno_requerido
def editar_promocion(request, id_discoteca, id_promocion):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    promocion = obtener_promocion_de_discoteca(discoteca, id_promocion)
    formulario = PromocionForm(request.POST or None, request.FILES or None, instance=promocion)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "La promocion fue actualizada correctamente.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/form_promocion.html",
        {"discoteca": discoteca, "formulario": formulario, "promocion": promocion},
    )


@dueno_requerido
def eliminar_promocion(request, id_discoteca, id_promocion):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    promocion = obtener_promocion_de_discoteca(discoteca, id_promocion)
    if request.method == "POST":
        promocion.delete()
        messages.success(request, "La promocion fue eliminada.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/confirmar_eliminacion.html",
        {
            "objeto": promocion,
            "tipo_objeto": "promocion",
            "titulo_confirmacion": "Eliminar promocion",
            "mensaje_confirmacion": "La promocion dejara de estar visible para los visitantes.",
            "url_cancelar": reverse("panel:detalle_discoteca", kwargs={"id_discoteca": discoteca.pk}),
        },
    )


@dueno_requerido
def crear_multimedia(request, id_discoteca):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    formulario = MultimediaDiscotecaForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and formulario.is_valid():
        multimedia = formulario.save(commit=False)
        multimedia.discoteca = discoteca
        multimedia.save()
        messages.success(request, "El recurso multimedia fue registrado correctamente.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(request, "panel/form_multimedia.html", {"discoteca": discoteca, "formulario": formulario})


@dueno_requerido
def editar_multimedia(request, id_discoteca, id_multimedia):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    multimedia = obtener_multimedia_de_discoteca(discoteca, id_multimedia)
    formulario = MultimediaDiscotecaForm(request.POST or None, request.FILES or None, instance=multimedia)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "El recurso multimedia fue actualizado.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/form_multimedia.html",
        {"discoteca": discoteca, "formulario": formulario, "multimedia": multimedia},
    )


@dueno_requerido
def eliminar_multimedia(request, id_discoteca, id_multimedia):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    multimedia = obtener_multimedia_de_discoteca(discoteca, id_multimedia)
    if request.method == "POST":
        multimedia.delete()
        messages.success(request, "El recurso multimedia fue eliminado.")
        return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
    return render(
        request,
        "panel/confirmar_eliminacion.html",
        {
            "objeto": multimedia,
            "tipo_objeto": "recurso multimedia",
            "titulo_confirmacion": "Eliminar recurso multimedia",
            "mensaje_confirmacion": "Este contenido dejara de formar parte de la vitrina publica de la discoteca.",
            "url_cancelar": reverse("panel:detalle_discoteca", kwargs={"id_discoteca": discoteca.pk}),
        },
    )


@dueno_requerido
def establecer_portada_multimedia(request, id_discoteca, id_multimedia):
    discoteca = obtener_discoteca_del_dueno(request.dueno_autenticado, id_discoteca)
    multimedia = obtener_multimedia_de_discoteca(discoteca, id_multimedia)
    if request.method == "POST":
        discoteca.multimedia.update(es_portada=False)
        multimedia.es_portada = True
        multimedia.save()
        messages.success(request, "La portada publica fue actualizada.")
    return redirect("panel:detalle_discoteca", id_discoteca=discoteca.pk)
