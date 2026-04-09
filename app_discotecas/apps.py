from django.apps import AppConfig


class AppDiscotecasConfig(AppConfig):
    default_auto_field = "django.db.models.AutoField"
    name = "app_discotecas"
    verbose_name = "Discotecas"

    def ready(self):
        from . import signals  # noqa: F401

