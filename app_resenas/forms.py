from django import forms

from config.formularios import FormularioBootstrapMixin
from config.validadores import normalizar_espacios, validar_apodo_simple

from .models import Resena


class ResenaForm(FormularioBootstrapMixin, forms.ModelForm):
    class Meta:
        model = Resena
        fields = ["apodo_visitante", "puntuacion_estrellas", "comentario_resena"]
        widgets = {
            "puntuacion_estrellas": forms.Select(
                choices=[
                    (1, "1 estrella"),
                    (2, "2 estrellas"),
                    (3, "3 estrellas"),
                    (4, "4 estrellas"),
                    (5, "5 estrellas"),
                ]
            ),
            "comentario_resena": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["apodo_visitante"].widget.attrs.setdefault("placeholder", "Ej. Tavo, Caro24, NocheFan")
        self.fields["apodo_visitante"].widget.attrs["pattern"] = "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+"

    def clean_apodo_visitante(self):
        return validar_apodo_simple(self.cleaned_data["apodo_visitante"], "Apodo")

    def clean_comentario_resena(self):
        return normalizar_espacios(self.cleaned_data["comentario_resena"])
