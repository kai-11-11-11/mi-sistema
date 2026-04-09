from django import forms
from django.contrib.auth.hashers import make_password

from config.formularios import FormularioBootstrapMixin
from config.validadores import validar_numero_contacto, validar_solo_letras

from .models import Dueno


class RegistroDuenoForm(FormularioBootstrapMixin, forms.ModelForm):
    contrasena = forms.CharField(
        label="Contrasena",
        min_length=8,
        widget=forms.PasswordInput(attrs={"placeholder": "Minimo 8 caracteres"}),
    )
    confirmar_contrasena = forms.CharField(
        label="Confirmar contrasena",
        min_length=8,
        widget=forms.PasswordInput(attrs={"placeholder": "Repite tu contrasena"}),
    )

    class Meta:
        model = Dueno
        fields = ["nombres", "apellidos", "correo", "telefono", "contrasena", "confirmar_contrasena"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["nombres"].widget.attrs.setdefault("placeholder", "Ej. Carlos Alberto")
        self.fields["apellidos"].widget.attrs.setdefault("placeholder", "Ej. Mamani Quispe")
        self.fields["correo"].widget.attrs.setdefault("placeholder", "correo@ejemplo.com")
        self.fields["nombres"].widget.attrs["pattern"] = "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]+"
        self.fields["apellidos"].widget.attrs["pattern"] = "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]+"
        self.fields["telefono"].widget.attrs.update(
            {
                "placeholder": "Ej. 76543210 o 59176543210",
                "type": "tel",
                "inputmode": "numeric",
                "pattern": "[1-9][0-9]{7,14}",
                "maxlength": "15",
                "autocomplete": "tel",
                "data-solo-digitos": "true",
            }
        )
        self.fields["telefono"].help_text = (
            "Escribe solo numeros. No puede iniciar en 0. Puedes usar 8 digitos o incluir 591 al inicio."
        )

    def clean_nombres(self):
        return validar_solo_letras(self.cleaned_data["nombres"], "Nombres")

    def clean_apellidos(self):
        return validar_solo_letras(self.cleaned_data["apellidos"], "Apellidos")

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()
        if Dueno.objects.filter(correo__iexact=correo).exists():
            raise forms.ValidationError("Ya existe un dueno registrado con este correo.")
        return correo

    def clean_telefono(self):
        return validar_numero_contacto(self.cleaned_data.get("telefono"), "Telefono")

    def clean(self):
        datos = super().clean()
        contrasena = datos.get("contrasena")
        confirmar = datos.get("confirmar_contrasena")

        if contrasena and confirmar and contrasena != confirmar:
            self.add_error("confirmar_contrasena", "Las contrasenas no coinciden.")

        return datos

    def save(self, commit=True):
        dueno = super().save(commit=False)
        dueno.correo = self.cleaned_data["correo"].lower()
        dueno.contrasena = make_password(self.cleaned_data["contrasena"])
        if commit:
            dueno.save()
        return dueno


class LoginDuenoForm(FormularioBootstrapMixin, forms.Form):
    correo = forms.EmailField(label="Correo", widget=forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}))
    contrasena = forms.CharField(label="Contrasena", widget=forms.PasswordInput())

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()


class OlvideContrasenaVerificacionForm(FormularioBootstrapMixin, forms.Form):
    correo = forms.EmailField(
        label="Correo registrado",
        widget=forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com", "autocomplete": "email"}),
    )
    telefono = forms.CharField(
        label="Telefono registrado",
        max_length=15,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Ej. 76543210 o 59176543210",
                "type": "tel",
                "inputmode": "numeric",
                "pattern": "[1-9][0-9]{7,14}",
                "maxlength": "15",
                "autocomplete": "tel",
                "data-solo-digitos": "true",
            }
        ),
        help_text="Usa el mismo numero que registraste como dueno.",
    )

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()

    def clean_telefono(self):
        return validar_numero_contacto(self.cleaned_data.get("telefono"), "Telefono registrado")


class RestablecerContrasenaForm(FormularioBootstrapMixin, forms.Form):
    contrasena_nueva = forms.CharField(
        label="Nueva contrasena",
        min_length=8,
        widget=forms.PasswordInput(attrs={"placeholder": "Minimo 8 caracteres", "autocomplete": "new-password"}),
    )
    confirmar_contrasena = forms.CharField(
        label="Confirmar nueva contrasena",
        min_length=8,
        widget=forms.PasswordInput(attrs={"placeholder": "Repite la nueva contrasena", "autocomplete": "new-password"}),
    )

    def clean(self):
        datos = super().clean()
        contrasena = datos.get("contrasena_nueva")
        confirmar = datos.get("confirmar_contrasena")

        if contrasena and confirmar and contrasena != confirmar:
            self.add_error("confirmar_contrasena", "Las contrasenas no coinciden.")

        return datos
