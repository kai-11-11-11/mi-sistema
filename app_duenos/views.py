from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.shortcuts import redirect, render
from django.utils import timezone

from config.decoradores import invitado_dueno_requerido
from config.validadores import normalizar_numero_contacto

from .forms import (
    LoginDuenoForm,
    OlvideContrasenaVerificacionForm,
    RegistroDuenoForm,
    RestablecerContrasenaForm,
)
from .models import Dueno
from .sesiones import autenticar_dueno, cerrar_sesion_dueno, iniciar_sesion_dueno


CLAVE_RESET_DUENO_SESSION = "reset_dueno_id"
CLAVE_RESET_EXPIRA_SESSION = "reset_dueno_expira"


def iniciar_proceso_restablecimiento(request, dueno):
    request.session.cycle_key()
    request.session[CLAVE_RESET_DUENO_SESSION] = dueno.pk
    request.session[CLAVE_RESET_EXPIRA_SESSION] = (timezone.now() + timedelta(minutes=15)).isoformat()


def limpiar_proceso_restablecimiento(request):
    request.session.pop(CLAVE_RESET_DUENO_SESSION, None)
    request.session.pop(CLAVE_RESET_EXPIRA_SESSION, None)


def obtener_dueno_para_restablecimiento(request):
    dueno_id = request.session.get(CLAVE_RESET_DUENO_SESSION)
    expira = request.session.get(CLAVE_RESET_EXPIRA_SESSION)

    if not dueno_id or not expira:
        return None

    try:
        fecha_expiracion = datetime.fromisoformat(expira)
        if timezone.is_naive(fecha_expiracion):
            fecha_expiracion = timezone.make_aware(fecha_expiracion, timezone.get_current_timezone())
    except ValueError:
        limpiar_proceso_restablecimiento(request)
        return None

    if timezone.now() > fecha_expiracion:
        limpiar_proceso_restablecimiento(request)
        return None

    try:
        return Dueno.objects.get(pk=dueno_id)
    except Dueno.DoesNotExist:
        limpiar_proceso_restablecimiento(request)
        return None


@invitado_dueno_requerido
def registro_dueno(request):
    formulario = RegistroDuenoForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "Tu cuenta de dueno fue creada correctamente. Ahora inicia sesion.")
        return redirect("duenos:login")
    return render(request, "duenos/registro.html", {"formulario": formulario})


@invitado_dueno_requerido
def login_dueno(request):
    formulario = LoginDuenoForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        dueno = autenticar_dueno(
            correo=formulario.cleaned_data["correo"],
            contrasena=formulario.cleaned_data["contrasena"],
        )
        if dueno:
            iniciar_sesion_dueno(request, dueno)
            messages.success(request, f"Bienvenido, {dueno.nombres}.")
            return redirect("panel:dashboard")
        messages.error(request, "Credenciales incorrectas. Verifica tu correo y contrasena.")
    return render(request, "duenos/login.html", {"formulario": formulario})


@invitado_dueno_requerido
def olvide_contrasena(request):
    dueno_restablecimiento = obtener_dueno_para_restablecimiento(request)
    formulario_verificacion = OlvideContrasenaVerificacionForm()
    formulario_contrasena = RestablecerContrasenaForm()
    paso_actual = "restablecimiento" if dueno_restablecimiento else "verificacion"

    if request.method == "POST":
        accion = request.POST.get("accion")

        if accion == "verificar":
            formulario_verificacion = OlvideContrasenaVerificacionForm(request.POST)
            if formulario_verificacion.is_valid():
                correo = formulario_verificacion.cleaned_data["correo"]
                telefono = formulario_verificacion.cleaned_data["telefono"]
                dueno = Dueno.objects.filter(correo__iexact=correo).first()

                if dueno and normalizar_numero_contacto(dueno.telefono) == telefono:
                    iniciar_proceso_restablecimiento(request, dueno)
                    messages.success(
                        request,
                        "Verificacion completada. Ahora puedes crear una nueva contrasena para tu cuenta.",
                    )
                    return redirect("duenos:olvide_contrasena")

                formulario_verificacion.add_error(
                    None,
                    "No encontramos una cuenta que coincida con ese correo y telefono.",
                )

        elif accion == "restablecer":
            dueno_restablecimiento = obtener_dueno_para_restablecimiento(request)
            if dueno_restablecimiento is None:
                messages.error(request, "La verificacion ya no es valida. Vuelve a iniciar el proceso.")
                return redirect("duenos:olvide_contrasena")

            formulario_contrasena = RestablecerContrasenaForm(request.POST)
            paso_actual = "restablecimiento"

            if formulario_contrasena.is_valid():
                dueno_restablecimiento.contrasena = make_password(
                    formulario_contrasena.cleaned_data["contrasena_nueva"]
                )
                dueno_restablecimiento.save(update_fields=["contrasena"])
                limpiar_proceso_restablecimiento(request)
                messages.success(request, "Tu contrasena fue actualizada correctamente. Ya puedes iniciar sesion.")
                return redirect("duenos:login")

    contexto = {
        "formulario_verificacion": formulario_verificacion,
        "formulario_contrasena": formulario_contrasena,
        "paso_actual": paso_actual,
        "dueno_restablecimiento": dueno_restablecimiento,
    }
    return render(request, "duenos/olvide_contrasena.html", contexto)


def logout_dueno(request):
    cerrar_sesion_dueno(request)
    limpiar_proceso_restablecimiento(request)
    messages.success(request, "Tu sesion fue cerrada correctamente.")
    return redirect("publico:inicio")
