from django import forms

from config.formularios import FormularioBootstrapMixin
from config.validadores import normalizar_espacios


class ConfirmacionEliminacionDiscotecaForm(FormularioBootstrapMixin, forms.Form):
    confirmacion_nombre = forms.CharField(
        label="Escribe el nombre exacto de la discoteca",
        widget=forms.TextInput(attrs={"placeholder": "Nombre de la discoteca"}),
        help_text="Esta confirmacion evita eliminaciones accidentales.",
    )

    def __init__(self, *args, nombre_esperado="", **kwargs):
        self.nombre_esperado = normalizar_espacios(nombre_esperado)
        super().__init__(*args, **kwargs)
        if self.nombre_esperado:
            self.fields["confirmacion_nombre"].widget.attrs["placeholder"] = self.nombre_esperado

    def clean_confirmacion_nombre(self):
        valor = normalizar_espacios(self.cleaned_data["confirmacion_nombre"])
        if valor.casefold() != self.nombre_esperado.casefold():
            raise forms.ValidationError("Debes escribir el nombre exacto de la discoteca para continuar.")
        return valor
