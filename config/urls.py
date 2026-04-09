from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("", include(("app_discotecas.urls", "app_discotecas"), namespace="publico")),
    path("duenos/", include(("app_duenos.urls", "app_duenos"), namespace="duenos")),
    path("panel/", include(("app_panel.urls", "app_panel"), namespace="panel")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
