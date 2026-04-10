from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard_dueno, name="dashboard"),
    path("discotecas/", views.listar_discotecas_dueno, name="mis_discotecas"),
    path("discotecas/nueva/", views.crear_discoteca, name="crear_discoteca"),
    path("discotecas/<int:id_discoteca>/", views.detalle_discoteca_panel, name="detalle_discoteca"),
    path("discotecas/<int:id_discoteca>/editar/", views.editar_discoteca, name="editar_discoteca"),
    path("discotecas/<int:id_discoteca>/eliminar/", views.eliminar_discoteca, name="eliminar_discoteca"),
    path(
        "discotecas/<int:id_discoteca>/configuracion/",
        views.editar_configuracion_discoteca,
        name="configuracion_discoteca",
    ),
    path("discotecas/<int:id_discoteca>/generos/", views.editar_generos_discoteca, name="generos_discoteca"),
    path(
        "discotecas/<int:id_discoteca>/tipos-bebida/",
        views.editar_tipos_bebida_discoteca,
        name="tipos_bebida_discoteca",
    ),
    path(
        "discotecas/<int:id_discoteca>/catalogo/<int:id_imagen>/eliminar/",
        views.eliminar_imagen_catalogo,
        name="eliminar_imagen_catalogo",
    ),
    path("discotecas/<int:id_discoteca>/eventos/nuevo/", views.crear_evento, name="crear_evento"),
    path(
        "discotecas/<int:id_discoteca>/eventos/<int:id_evento>/editar/",
        views.editar_evento,
        name="editar_evento",
    ),
    path(
        "discotecas/<int:id_discoteca>/eventos/<int:id_evento>/eliminar/",
        views.eliminar_evento,
        name="eliminar_evento",
    ),
    path("discotecas/<int:id_discoteca>/promociones/nueva/", views.crear_promocion, name="crear_promocion"),
    path(
        "discotecas/<int:id_discoteca>/promociones/<int:id_promocion>/editar/",
        views.editar_promocion,
        name="editar_promocion",
    ),
    path(
        "discotecas/<int:id_discoteca>/promociones/<int:id_promocion>/eliminar/",
        views.eliminar_promocion,
        name="eliminar_promocion",
    ),
    path("discotecas/<int:id_discoteca>/multimedia/nueva/", views.crear_multimedia, name="crear_multimedia"),
    path(
        "discotecas/<int:id_discoteca>/multimedia/<int:id_multimedia>/editar/",
        views.editar_multimedia,
        name="editar_multimedia",
    ),
    path(
        "discotecas/<int:id_discoteca>/multimedia/<int:id_multimedia>/eliminar/",
        views.eliminar_multimedia,
        name="eliminar_multimedia",
    ),
    path(
        "discotecas/<int:id_discoteca>/multimedia/<int:id_multimedia>/portada/",
        views.establecer_portada_multimedia,
        name="establecer_portada",
    ),
]
