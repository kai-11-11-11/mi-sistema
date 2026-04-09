from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio_publico, name="inicio"),
    path("discotecas/", views.lista_discotecas, name="lista_discotecas"),
    path("discotecas/<int:id_discoteca>/", views.detalle_discoteca_publica, name="detalle_discoteca"),
    path(
        "discotecas/<int:id_discoteca>/resena/",
        views.registrar_resena_publica,
        name="registrar_resena",
    ),
]

