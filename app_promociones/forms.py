from django import forms
from django.utils import timezone

from config.formularios import FormularioBootstrapMixin
from config.recursos import guardar_archivo_subido, validar_archivo_imagen
from config.validadores import normalizar_espacios, validar_alfanumerico_simple

from .models import Promocion


class PromocionForm(FormularioBootstrapMixin, forms.ModelForm):
    archivo_imagen = forms.FileField(
        label="Subir imagen de la promocion",
        required=False,
        help_text="Sube una imagen para explicar visualmente la promocion.",
        widget=forms.FileInput(attrs={"accept": "image/*"}),
    )

    secciones_config = [
        {
            "titulo": "Contenido promocional",
            "descripcion": "Presenta la oferta de forma clara y atractiva.",
            "campos": [("titulo_promocion", 8), ("archivo_imagen", 4), ("descripcion_promocion", 12)],
        },
        {
            "titulo": "Vigencia",
            "descripcion": "Indica desde cuando y hasta cuando estara activa la promocion.",
            "campos": [("fecha_hora_inicio", 6), ("fecha_hora_fin", 6)],
        },
    ]

    class Meta:
        model = Promocion
        exclude = ["discoteca", "url_imagen_promocion"]
        widgets = {
            "descripcion_promocion": forms.Textarea(attrs={"rows": 4}),
            "fecha_hora_inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "fecha_hora_fin": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def _minimo_datetime_local(self):
        hoy = timezone.localdate()
        return f"{hoy.isoformat()}T00:00"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        minimo = self._minimo_datetime_local()
        self.fields["fecha_hora_inicio"].widget.attrs["min"] = minimo
        self.fields["fecha_hora_fin"].widget.attrs["min"] = minimo
        self.fields["titulo_promocion"].widget.attrs.setdefault("placeholder", "Ej. 2x1 hasta medianoche, combo de bienvenida, ladies night")
        self.fields["titulo_promocion"].widget.attrs["pattern"] = "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+"

    def clean_titulo_promocion(self):
        return validar_alfanumerico_simple(self.cleaned_data["titulo_promocion"], "Titulo de la promocion")

    def clean_descripcion_promocion(self):
        return normalizar_espacios(self.cleaned_data.get("descripcion_promocion"))

    def clean_archivo_imagen(self):
        return validar_archivo_imagen(self.cleaned_data.get("archivo_imagen"))

    def clean(self):
        datos = super().clean()
        inicio = datos.get("fecha_hora_inicio")
        fin = datos.get("fecha_hora_fin")
        hoy = timezone.localdate()

        if inicio and inicio.date() < hoy:
            self.add_error("fecha_hora_inicio", "La fecha de inicio no puede ser anterior a hoy.")
        if fin and fin.date() < hoy:
            self.add_error("fecha_hora_fin", "La fecha de fin no puede ser anterior a hoy.")
        if inicio and fin and fin <= inicio:
            self.add_error("fecha_hora_fin", "La fecha de fin debe ser igual o posterior a la fecha de inicio.")

        return datos
    def save(self, commit=True):
        promocion = super().save(commit=False)
        archivo_imagen = self.cleaned_data.get("archivo_imagen")

        if archivo_imagen:
            promocion.url_imagen_promocion = guardar_archivo_subido(archivo_imagen, "promociones")

        if commit:
            promocion.save()
        return promocion
