from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect

from app_duenos.sesiones import obtener_dueno_autenticado


def dueno_requerido(vista):
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        dueno = obtener_dueno_autenticado(request)
        if not dueno:
            messages.error(request, "Debes iniciar sesión como dueño para continuar.")
            return redirect("duenos:login")
        request.dueno_autenticado = dueno
        return vista(request, *args, **kwargs)

    return envoltura


def invitado_dueno_requerido(vista):
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        dueno = obtener_dueno_autenticado(request)
        if dueno:
            return redirect("panel:dashboard")
        return vista(request, *args, **kwargs)

    return envoltura

