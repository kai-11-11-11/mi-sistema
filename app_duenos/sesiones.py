from django.contrib.auth.hashers import check_password

from .models import Dueno

CLAVE_DUENO_SESSION = "dueno_id"


def autenticar_dueno(correo, contrasena):
    try:
        dueno = Dueno.objects.get(correo__iexact=correo.strip())
    except Dueno.DoesNotExist:
        return None

    if check_password(contrasena, dueno.contrasena):
        return dueno
    return None


def iniciar_sesion_dueno(request, dueno):
    request.session.cycle_key()
    request.session[CLAVE_DUENO_SESSION] = dueno.pk


def cerrar_sesion_dueno(request):
    if CLAVE_DUENO_SESSION in request.session:
        del request.session[CLAVE_DUENO_SESSION]
    request.session.cycle_key()


def obtener_dueno_autenticado(request):
    if hasattr(request, "_dueno_cache"):
        return request._dueno_cache

    dueno_id = request.session.get(CLAVE_DUENO_SESSION)
    if not dueno_id:
        request._dueno_cache = None
        return None

    try:
        dueno = Dueno.objects.get(pk=dueno_id)
    except Dueno.DoesNotExist:
        request.session.pop(CLAVE_DUENO_SESSION, None)
        request._dueno_cache = None
        return None

    request._dueno_cache = dueno
    return dueno

