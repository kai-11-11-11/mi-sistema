from django.core.management.base import BaseCommand

from app_discotecas.models import GeneroMusical


class Command(BaseCommand):
    help = "Carga generos musicales base para WASO LA NOCHE."

    def handle(self, *args, **options):
        generos = [
            "Cumbia",
            "Reggaeton",
            "Electronica",
            "Salsa",
            "Bachata",
            "Rock",
            "Pop latino",
            "Folclore fusion",
        ]

        total_generos = 0

        for nombre in generos:
            _, creado = GeneroMusical.objects.get_or_create(nombre_genero=nombre)
            total_generos += int(creado)

        self.stdout.write(
            self.style.SUCCESS(
                f"Catalogo cargado correctamente. Generos nuevos: {total_generos}."
            )
        )
