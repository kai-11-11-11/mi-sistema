from django import forms
from django.contrib.auth.hashers import make_password
from config.formularios import FormularioBootstrapMixin
from config.validadores import validar_numero_contacto, validar_solo_letras
from .models import Dueno

class RegistroDuenoForm(FormularioBootstrapMixin, forms.ModelForm):
    contrasena = forms.CharField(
        label="Contraseña",
        min_length=8,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Mínimo 8 caracteres",
                "class": "form-control",
            }
        ),
    )
    confirmar_contrasena = forms.CharField(
        label="Confirmar contraseña",
        min_length=8,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Repite tu contraseña",
                "class": "form-control",
            }
        ),
    )

    class Meta:
        model = Dueno
        fields = [
            "nombres",
            "apellidos",
            "correo",
            "telefono",
            "contrasena",
            "confirmar_contrasena",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nombres"].widget.attrs.update(
            {
                "placeholder": "Ej. Carlos Alberto",
                "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]+",
                "title": "Solo letras y espacios. No se permiten números ni símbolos.",
                "class": "form-control",
                "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]/g, '')",
            }
        )
        self.fields["apellidos"].widget.attrs.update(
            {
                "placeholder": "Ej. Mamani Quispe",
                "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]+",
                "title": "Solo letras y espacios. No se permiten números ni símbolos.",
                "class": "form-control",
                "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]/g, '')",
            }
        )
        self.fields["correo"].widget.attrs.update(
            {
                "placeholder": "correo@ejemplo.com",
                "class": "form-control",
                "type": "email",
                "autocomplete": "email",
            }
        )
        self.fields["telefono"].widget.attrs.update(
            {
                "placeholder": "Ej. 76543210 o 59176543210",
                "type": "tel",
                "inputmode": "numeric",
                "pattern": "[1-9][0-9]{7,14}",
                "maxlength": "15",
                "autocomplete": "tel",
                "title": "Ingrese solo números, entre 8 y 15 dígitos. No puede iniciar con 0.",
                "class": "form-control",
                "data-solo-digitos": "true",
                "oninput": "this.value = this.value.replace(/\\D/g, '')",
            }
        )
        self.fields["telefono"].help_text = (
            "Escribe solo números. No puede iniciar en 0. "
            "Puedes usar 8 dígitos o incluir 591 al inicio."
        )

    def clean_nombres(self):
        return validar_solo_letras(self.cleaned_data["nombres"], "Nombres")

    def clean_apellidos(self):
        return validar_solo_letras(self.cleaned_data["apellidos"], "Apellidos")

    def clean_correo(self):
        correo = self.cleaned_data["correo"].strip().lower()
        if Dueno.objects.filter(correo__iexact=correo).exists():
            raise forms.ValidationError("Ya existe un dueño registrado con este correo.")
        return correo

    def clean_telefono(self):
        return validar_numero_contacto(self.cleaned_data.get("telefono"), "Teléfono")

    def clean(self):
        datos = super().clean()
        contrasena = datos.get("contrasena")
        confirmar = datos.get("confirmar_contrasena")

        if contrasena and confirmar and contrasena != confirmar:
            self.add_error("confirmar_contrasena", "Las contraseñas no coinciden.")
        return datos

    def save(self, commit=True):
        dueno = super().save(commit=False)
        dueno.correo = self.cleaned_data["correo"].lower()
        dueno.contrasena = make_password(self.cleaned_data["contrasena"])
        if commit:
            dueno.save()
        return dueno


class LoginDuenoForm(FormularioBootstrapMixin, forms.Form):
    correo = forms.EmailField(
        label="Correo",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "correo@ejemplo.com",
                "class": "form-control",
                "autocomplete": "email",
            }
        ),
    )
    contrasena = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()


class OlvideContrasenaVerificacionForm(FormularioBootstrapMixin, forms.Form):
    correo = forms.EmailField(
        label="Correo registrado",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "correo@ejemplo.com",
                "class": "form-control",
                "autocomplete": "email",
            }
        ),
    )
    telefono = forms.CharField(
        label="Teléfono registrado",
        max_length=15,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Ej. 76543210 o 59176543210",
                "type": "tel",
                "inputmode": "numeric",
                "pattern": "[1-9][0-9]{7,14}",
                "maxlength": "15",
                "autocomplete": "tel",
                "title": "Ingrese solo números, entre 8 y 15 dígitos.",
                "class": "form-control",
                "data-solo-digitos": "true",
                "oninput": "this.value = this.value.replace(/\\D/g, '')",
            }
        ),
        help_text="Usa el mismo número que registraste como dueño.",
    )

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()

    def clean_telefono(self):
        return validar_numero_contacto(self.cleaned_data.get("telefono"), "Teléfono registrado")


class RestablecerContrasenaForm(FormularioBootstrapMixin, forms.Form):
    contrasena_nueva = forms.CharField(
        label="Nueva contraseña",
        min_length=8,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Mínimo 8 caracteres",
                "class": "form-control",
                "autocomplete": "new-password",
            }
        ),
    )
    confirmar_contrasena = forms.CharField(
        label="Confirmar nueva contraseña",
        min_length=8,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Repite la nueva contraseña",
                "class": "form-control",
                "autocomplete": "new-password",
            }
        ),
    )

    def clean(self):
        datos = super().clean()
        contrasena = datos.get("contrasena_nueva")
        confirmar = datos.get("confirmar_contrasena")

        if contrasena and confirmar and contrasena != confirmar:
            self.add_error("confirmar_contrasena", "Las contraseñas no coinciden.")
        return datos