from django import forms
from django.utils import timezone

from config.formularios import FormularioBootstrapMixin
from config.recursos import guardar_archivo_subido, validar_archivo_imagen
from config.validadores import normalizar_espacios, validar_alfanumerico_simple

from .models import Evento


class EventoForm(FormularioBootstrapMixin, forms.ModelForm):
    archivo_imagen = forms.FileField(
        label="Subir imagen del evento",
        required=False,
        help_text="Sube un afiche, flyer o imagen promocional del evento.",
        widget=forms.FileInput(attrs={"accept": "image/*"}),
    )

    secciones_config = [
        {
            "titulo": "Informacion principal",
            "descripcion": "Resume el evento como lo veran tus visitantes en la pagina publica.",
            "campos": [("titulo_evento", 8), ("artista_invitado", 4), ("descripcion_evento", 12), ("archivo_imagen", 12)],
        },
        {
            "titulo": "Fechas y precio",
            "descripcion": "Define cuando empieza, cuando termina y cuanto cuesta asistir.",
            "campos": [("fecha_hora_inicio", 6), ("fecha_hora_fin", 6), ("precio_evento", 4)],
        },
    ]

    class Meta:
        model = Evento
        exclude = ["discoteca", "url_imagen_evento"]
        widgets = {
            "descripcion_evento": forms.Textarea(attrs={"rows": 4}),
            "fecha_hora_inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "fecha_hora_fin": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "precio_evento": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
        }

    def _minimo_datetime_local(self):
        hoy = timezone.localdate()
        return f"{hoy.isoformat()}T00:00"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        minimo = self._minimo_datetime_local()
        self.fields["fecha_hora_inicio"].widget.attrs["min"] = minimo
        self.fields["fecha_hora_fin"].widget.attrs["min"] = minimo
        self.fields["titulo_evento"].widget.attrs.setdefault("placeholder", "Ej. Noche de reggaeton, fiesta blanca, after office")
        self.fields["titulo_evento"].widget.attrs["pattern"] = "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+"
        self.fields["artista_invitado"].widget.attrs.setdefault("placeholder", "Opcional")
        self.fields["artista_invitado"].widget.attrs["pattern"] = "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+"

    def clean_titulo_evento(self):
        return validar_alfanumerico_simple(self.cleaned_data["titulo_evento"], "Titulo del evento")

    def clean_artista_invitado(self):
        return validar_alfanumerico_simple(self.cleaned_data.get("artista_invitado"), "Artista invitado")

    def clean_descripcion_evento(self):
        return normalizar_espacios(self.cleaned_data.get("descripcion_evento"))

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
        evento = super().save(commit=False)
        archivo_imagen = self.cleaned_data.get("archivo_imagen")

        if archivo_imagen:
            evento.url_imagen_evento = guardar_archivo_subido(archivo_imagen, "eventos")

        if commit:
            evento.save()
        return evento
