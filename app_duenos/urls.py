from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.registro_dueno, name="registro"),
    path("login/", views.login_dueno, name="login"),
    path("olvide-contrasena/", views.olvide_contrasena, name="olvide_contrasena"),
    path("logout/", views.logout_dueno, name="logout"),
]
