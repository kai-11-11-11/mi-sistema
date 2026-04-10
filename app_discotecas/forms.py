import re

from django import forms


from config.formularios import FormularioBootstrapMixin
from config.recursos import (
    extraer_datos_google_maps,
    guardar_archivo_subido,
    validar_archivo_imagen,
    validar_archivo_video,
)
from config.validadores import (
    normalizar_espacios,
    validar_alfanumerico_simple,
    validar_numero_contacto,
    validar_solo_letras,
)

from .models import (
    ConfiguracionPaginaDiscoteca,
    Discoteca,
    GeneroMusical,
    MultimediaDiscoteca,
)


def normalizar_nombre_catalogo(valor):
    return " ".join((valor or "").split())


class DiscotecaForm(FormularioBootstrapMixin, forms.ModelForm):
    archivo_logo = forms.FileField(
        label="Subir logo o imagen principal",
        required=False,
        help_text="Sube una imagen representativa. También puede ser el logo de tu discoteca.",
        widget=forms.FileInput(attrs={"accept": "image/*,.jpg,.jpeg,.png,.webp,.gif,.avif,.svg"}),
    )
    enlace_google_maps = forms.URLField(
        label="Enlace de Google Maps",
        required=False,
        help_text=(
            "Opcional. Pega aquí el enlace compartido de Google Maps. "
            "El formulario intentará completar dirección, ciudad o zona automáticamente."
        ),
    )

    secciones_config = [
        {
            "titulo": "Identidad de la discoteca",
            "descripcion": "Lo principal que verá el visitante al entrar a tu página pública.",
            "campos": [
                ("nombre_discoteca", 6),
                ("archivo_logo", 6),
                ("encuadre_logo_x", 6),
                ("encuadre_logo_y", 6),
                ("descripcion", 12),
            ],
        },
        {
            "titulo": "Ubicación guiada",
            "descripcion": "Escribe la dirección como la buscarías en Google Maps. No hace falta llenar latitud o longitud manualmente.",
            "campos": [
                ("ciudad", 4),
                ("zona", 4),
                ("direccion", 12),
                ("referencia_direccion", 12),
                ("enlace_google_maps", 12),
            ],
        },
        {
            "titulo": "Contacto y operación",
            "descripcion": "Estos datos ayudan al visitante a saber cómo comunicarse y cuándo asistir.",
            "campos": [
                ("telefono_contacto", 4),
                ("whatsapp_contacto", 4),
                ("precio_entrada", 4),
                ("hora_apertura", 6),
                ("hora_cierre", 6),
            ],
        },
    ]

    class Meta:
        model = Discoteca
        exclude = ["dueno", "generos_musicales", "url_logo", "latitud", "longitud"]
        widgets = {
            "descripcion": forms.Textarea(attrs={"rows": 4}),
            "hora_apertura": forms.TimeInput(attrs={"type": "time"}),
            "hora_cierre": forms.TimeInput(attrs={"type": "time"}),
            "precio_entrada": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "encuadre_logo_x": forms.NumberInput(attrs={"type": "range", "min": "0", "max": "100", "step": "1"}),
            "encuadre_logo_y": forms.NumberInput(attrs={"type": "range", "min": "0", "max": "100", "step": "1"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ========== NOMBRE DISCOTECA ==========
        self.fields["nombre_discoteca"].widget.attrs.update({
            "placeholder": "Ej. Waso Club",
            "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+",
            "title": "Solo letras, números y espacios.",
            "class": "form-control",
            # Filtro inline: elimina cualquier carácter no permitido
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]/g, '')",
        })

        # ========== CIUDAD ==========
        self.fields["ciudad"].widget.attrs.update({
            "placeholder": "Ej. La Paz o El Alto",
            "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]+",
            "title": "Solo letras y espacios.",
            "class": "form-control",
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ\\s]/g, '')",
        })

        # ========== ZONA ==========
        self.fields["zona"].widget.attrs.update({
            "placeholder": "Ej. Sopocachi, San Miguel, Ceja",
            "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+",
            "title": "Solo letras, números y espacios.",
            "class": "form-control",
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]/g, '')",
        })

        # ========== DIRECCIÓN (no se bloquean caracteres, solo normalización en backend) ==========
        self.fields["direccion"].widget.attrs.update({
            "placeholder": "Ej. Av. Sánchez Lima #2450",
            "class": "form-control",
        })

        # ========== REFERENCIA DIRECCIÓN ==========
        self.fields["referencia_direccion"].widget.attrs.update({
            "placeholder": "Ej. Frente a la plaza, al lado de la estación, segundo piso, etc.",
            "class": "form-control",
        })

        # ========== ENLACE GOOGLE MAPS ==========
        self.fields["enlace_google_maps"].widget.attrs.update({
            "placeholder": "Pega aquí el enlace compartido de Google Maps",
            "class": "form-control",
            "data-google-maps-autofill": "true",
        })

        # ========== ENCUADRE LOGO ==========
        self.fields["encuadre_logo_x"].widget.attrs.update({
            "class": "form-range",
            "data-encuadre-x": "true",
        })
        self.fields["encuadre_logo_y"].widget.attrs.update({
            "class": "form-range",
            "data-encuadre-y": "true",
        })
        self.fields["encuadre_logo_x"].label = "Encuadre horizontal de la imagen"
        self.fields["encuadre_logo_y"].label = "Encuadre vertical de la imagen"
        self.fields["encuadre_logo_x"].help_text = (
            "Mueve la imagen de izquierda a derecha para decidir qué parte se verá mejor."
        )
        self.fields["encuadre_logo_y"].help_text = (
            "Mueve la imagen de arriba hacia abajo para elegir el mejor encuadre."
        )

        # ========== DESCRIPCIÓN (texto libre) ==========
        self.fields["descripcion"].widget.attrs.update({
            "placeholder": "Cuenta brevemente el ambiente, el público y la propuesta de la discoteca.",
            "class": "form-control",
        })

        # ========== TELÉFONO CONTACTO ==========
        self.fields["telefono_contacto"].widget.attrs.update({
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
        })
        self.fields["telefono_contacto"].help_text = (
            "El visitante podrá tocar este dato para llamar directamente. Escribe solo números y no puede iniciar en 0."
        )

        # ========== WHATSAPP CONTACTO ==========
        self.fields["whatsapp_contacto"].widget.attrs.update({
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
        })
        self.fields["whatsapp_contacto"].help_text = (
            "El visitante podrá abrir este número en WhatsApp. Escribe solo números y no puede iniciar en 0."
        )

        # El precio y horas ya tienen widgets adecuados (number/time)

    # ========== MÉTODOS DE LIMPIEZA (BACKEND) ==========
    def clean_nombre_discoteca(self):
        return validar_alfanumerico_simple(self.cleaned_data["nombre_discoteca"], "Nombre de discoteca")

    def clean_ciudad(self):
        return validar_solo_letras(self.cleaned_data["ciudad"], "Ciudad")

    def clean_zona(self):
        return validar_alfanumerico_simple(self.cleaned_data["zona"], "Zona")

    def clean_direccion(self):
        return normalizar_espacios(self.cleaned_data["direccion"])

    def clean_referencia_direccion(self):
        return normalizar_espacios(self.cleaned_data.get("referencia_direccion"))

    def clean_descripcion(self):
        return normalizar_espacios(self.cleaned_data.get("descripcion"))

    def clean_telefono_contacto(self):
        return validar_numero_contacto(self.cleaned_data.get("telefono_contacto"), "Teléfono de contacto")

    def clean_whatsapp_contacto(self):
        return validar_numero_contacto(self.cleaned_data.get("whatsapp_contacto"), "Número de WhatsApp")

    def clean_archivo_logo(self):
        return validar_archivo_imagen(self.cleaned_data.get("archivo_logo"))

    def clean(self):
        datos = super().clean()
        enlace_google_maps = datos.get("enlace_google_maps")

        if not enlace_google_maps:
            return datos

        datos_maps = extraer_datos_google_maps(enlace_google_maps)

        sugerencias = {
            "ciudad": datos_maps.get("ciudad"),
            "zona": datos_maps.get("zona"),
            "direccion": datos_maps.get("direccion"),
        }

        self._autocompletar_campo_desde_maps(
            datos,
            "ciudad",
            sugerencias["ciudad"],
            lambda valor: validar_solo_letras(valor, "Ciudad"),
        )
        self._autocompletar_campo_desde_maps(
            datos,
            "zona",
            sugerencias["zona"],
            lambda valor: validar_alfanumerico_simple(valor, "Zona"),
        )
        self._autocompletar_campo_desde_maps(
            datos,
            "direccion",
            sugerencias["direccion"],
            normalizar_espacios,
        )
        self._autocompletar_campo_desde_maps(
            datos,
            "referencia_direccion",
            datos_maps.get("referencia"),
            normalizar_espacios,
        )

        return datos

    def _autocompletar_campo_desde_maps(self, datos, nombre_campo, sugerencia, normalizador):
        if not sugerencia:
            return False

        valor_actual = datos.get(nombre_campo)
        if valor_actual is None:
            valor_actual = normalizar_espacios(self.data.get(nombre_campo))

        if valor_actual:
            return False

        try:
            valor_normalizado = normalizador(sugerencia)
        except forms.ValidationError:
            return False

        datos[nombre_campo] = valor_normalizado
        if nombre_campo in self.errors:
            del self.errors[nombre_campo]
        return True

    def save(self, commit=True):
        discoteca = super().save(commit=False)
        archivo_logo = self.cleaned_data.get("archivo_logo")
        enlace_google_maps = self.cleaned_data.get("enlace_google_maps")

        if archivo_logo:
            discoteca.url_logo = guardar_archivo_subido(archivo_logo, "logos_discotecas")

        if enlace_google_maps:
            datos_maps = extraer_datos_google_maps(enlace_google_maps)
            latitud = datos_maps.get("latitud")
            longitud = datos_maps.get("longitud")
            if latitud and longitud:
                discoteca.latitud = latitud
                discoteca.longitud = longitud
        elif {"ciudad", "zona", "direccion", "referencia_direccion"}.intersection(set(self.changed_data)):
            discoteca.latitud = None
            discoteca.longitud = None

        if commit:
            discoteca.save()
        return discoteca


class ConfiguracionPaginaDiscotecaForm(FormularioBootstrapMixin, forms.ModelForm):
    OPCIONES_BORDE = [
        ("redondeado", "Redondeado"),
        ("suave", "Suave"),
        ("cuadrado", "Cuadrado"),
    ]

    estilo_borde = forms.ChoiceField(
        label="Estilo de borde",
        choices=OPCIONES_BORDE,
        help_text="Elige el acabado visual de las tarjetas y bloques principales.",
    )

    secciones_config = [
        {
            "titulo": "Colores principales",
            "descripcion": "Define la personalidad visual de tu página pública.",
            "campos": [("color_primario", 6), ("color_secundario", 6), ("color_fondo", 6), ("color_texto", 6)],
        },
        {
            "titulo": "Estilo visual",
            "descripcion": "El sistema aplicará este borde a la portada y a varios bloques destacados.",
            "campos": [("estilo_borde", 12)],
        },
        {
            "titulo": "Bloques visibles",
            "descripcion": "Activa u oculta secciones según lo que quieras mostrar al visitante.",
            "campos": [("mostrar_eventos", 4), ("mostrar_promociones", 4), ("mostrar_galeria", 4)],
        },
    ]

    class Meta:
        model = ConfiguracionPaginaDiscoteca
        fields = [
            "color_primario",
            "color_secundario",
            "color_fondo",
            "color_texto",
            "estilo_borde",
            "mostrar_eventos",
            "mostrar_promociones",
            "mostrar_galeria",
        ]
        widgets = {
            "color_primario": forms.TextInput(attrs={"type": "color"}),
            "color_secundario": forms.TextInput(attrs={"type": "color"}),
            "color_fondo": forms.TextInput(attrs={"type": "color"}),
            "color_texto": forms.TextInput(attrs={"type": "color"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre in ["color_primario", "color_secundario", "color_fondo", "color_texto"]:
            self.fields[nombre].widget.attrs["class"] = "form-control form-control-color w-100"
        self.fields["mostrar_eventos"].label = "Mostrar eventos"
        self.fields["mostrar_promociones"].label = "Mostrar promociones"
        self.fields["mostrar_galeria"].label = "Mostrar galería"


class GestionarGenerosForm(FormularioBootstrapMixin, forms.Form):
    secciones_config = [
        {
            "titulo": "Selección de géneros",
            "descripcion": "Marca los estilos musicales que mejor representan a tu discoteca.",
            "campos": [("generos_musicales", 12)],
        }
    ]

    generos_musicales = forms.ModelMultipleChoiceField(
        label="Géneros musicales",
        queryset=GeneroMusical.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["generos_musicales"].queryset = GeneroMusical.objects.order_by("nombre_genero")


class GestionarTiposBebidaForm(FormularioBootstrapMixin, forms.Form):
    secciones_config = [
        {
            "titulo": "Barra y bebidas",
            "descripcion": "Escribe las bebidas o categorías principales de tu discoteca. La foto de la cartelera puedes subirla en multimedia.",
            "campos": [("bebidas_ofrecidas", 12)],
        }
    ]

    bebidas_ofrecidas = forms.CharField(
        label="Bebidas o categorías de barra",
        required=False,
        widget=forms.Textarea(
            attrs={
                "rows": 5,
                "placeholder": "Ej. Cerveza, whisky, vodka, ron, cócteles de la casa, shots, combos VIP",
            }
        ),
        help_text=(
            "Puedes escribir una lista separada por comas o por líneas. Si tienes una foto de la cartelera, súbela en la sección Multimedia."
        ),
    )

    def clean_bebidas_ofrecidas(self):
        valor = self.cleaned_data.get("bebidas_ofrecidas", "")
        fragmentos = []
        vistos = set()
        for fragmento in re.split(r"[,;\n/|]+", valor):
            limpio = normalizar_espacios(fragmento).strip(" .-")
            clave = limpio.lower()
            if not limpio or clave in vistos:
                continue
            vistos.add(clave)
            fragmentos.append(limpio)
        return ", ".join(fragmentos)


class CatalogoImagenesForm(FormularioBootstrapMixin, forms.Form):
    secciones_config = [
        {
            "titulo": "Catalogo en imagenes",
            "descripcion": "Sube una o varias imagenes con la cartelera real de bebidas o promociones de barra.",
            "campos": [("imagenes_catalogo", 12)],
        }
    ]

    imagenes_catalogo = forms.FileField(
        label="Imagen del catalogo (maximo 1)",
        required=False,
        help_text="Puedes subir solo 1 imagen. Formatos permitidos: JPG, PNG, WEBP, GIF, AVIF o SVG.",
        widget=forms.ClearableFileInput(attrs={"accept": "image/*,.jpg,.jpeg,.png,.webp,.gif,.avif,.svg"}),
    )

    def clean_imagenes_catalogo(self):
        archivo = self.files.get("imagenes_catalogo")
        if not archivo:
            return []

        validar_archivo_imagen(archivo)
        return [archivo]


class NuevoGeneroCatalogoForm(FormularioBootstrapMixin, forms.ModelForm):
    class Meta:
        model = GeneroMusical
        fields = ["nombre_genero"]
        labels = {"nombre_genero": "Nuevo género musical"}
        help_texts = {
            "nombre_genero": "Escribe el nombre tal como quieras verlo en el sistema, por ejemplo: Tech House, Trap Latino o Electro Cumbia.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["nombre_genero"].widget.attrs.update({
            "placeholder": "Ej. Tech House, Trap Latino, Morenada Fusión",
            "maxlength": "80",
            "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+",
            "title": "Solo letras, números y espacios.",
            "class": "form-control",
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]/g, '')",
        })

    def clean_nombre_genero(self):
        nombre = validar_alfanumerico_simple(self.cleaned_data["nombre_genero"], "Género musical")
        if len(nombre) < 2:
            raise forms.ValidationError("Escribe un género más descriptivo.")
        return nombre


class NuevoTipoBebidaCatalogoForm(FormularioBootstrapMixin, forms.Form):
    # Nota: Este formulario parece estar incompleto en el original; lo dejo tal cual.
    pass


class MultimediaDiscotecaForm(FormularioBootstrapMixin, forms.ModelForm):
    archivo_multimedia = forms.FileField(
        label="Subir archivo multimedia",
        required=False,
        help_text="Sube una imagen o un video corto. Si es video de YouTube o Vimeo, usa el enlace de abajo.",
        widget=forms.FileInput(attrs={"accept": "image/*,video/*,.jpg,.jpeg,.png,.webp,.gif,.avif,.svg,.mp4,.webm,.ogg,.mov,.m4v"}),
    )
    enlace_video = forms.URLField(
        label="Enlace de video",
        required=False,
        help_text="Usa este campo solo para videos externos como YouTube o Vimeo.",
    )

    secciones_config = [
        {
            "titulo": "Contenido multimedia",
            "descripcion": "Decide si vas a subir una imagen, un video propio o un enlace de video externo.",
            "campos": [
                ("tipo_multimedia", 4),
                ("titulo_multimedia", 8),
                ("archivo_multimedia", 12),
                ("enlace_video", 12),
            ],
        },
        {
            "titulo": "Presentación",
            "descripcion": "Controla el orden en el que se mostrará este recurso dentro de la página pública.",
            "campos": [("es_portada", 6), ("orden_visualizacion", 6)],
        },
    ]

    class Meta:
        model = MultimediaDiscoteca
        fields = [
            "tipo_multimedia",
            "titulo_multimedia",
            "es_portada",
            "orden_visualizacion",
        ]
        widgets = {
            "orden_visualizacion": forms.NumberInput(attrs={"min": "1"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["titulo_multimedia"].widget.attrs.update({
            "placeholder": "Ej. Portada principal, pista central, DJ invitado",
            "pattern": "[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]+",
            "title": "Solo letras, números y espacios.",
            "class": "form-control",
            "oninput": "this.value = this.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\\s]/g, '')",
        })

    def clean_titulo_multimedia(self):
        return validar_alfanumerico_simple(self.cleaned_data["titulo_multimedia"], "Título multimedia")

    def clean_archivo_multimedia(self):
        archivo = self.cleaned_data.get("archivo_multimedia")
        tipo = self.data.get("tipo_multimedia") or getattr(self.instance, "tipo_multimedia", "")
        if tipo == MultimediaDiscoteca.TIPO_VIDEO:
            return validar_archivo_video(archivo)
        return validar_archivo_imagen(archivo)

    def clean(self):
        datos = super().clean()
        tipo = datos.get("tipo_multimedia")
        archivo = datos.get("archivo_multimedia")
        enlace = datos.get("enlace_video")
        existente = getattr(self.instance, "url_multimedia", "")

        if tipo == MultimediaDiscoteca.TIPO_IMAGEN and not archivo and not existente:
            self.add_error("archivo_multimedia", "Debes subir una imagen para este recurso.")

        if tipo == MultimediaDiscoteca.TIPO_VIDEO and not archivo and not enlace and not existente:
            self.add_error("enlace_video", "Sube un video o pega un enlace de video.")

        return datos

    def save(self, commit=True):
        multimedia = super().save(commit=False)
        archivo = self.cleaned_data.get("archivo_multimedia")
        enlace = self.cleaned_data.get("enlace_video")

        if archivo:
            multimedia.url_multimedia = guardar_archivo_subido(archivo, "multimedia_discotecas")
        elif enlace:
            multimedia.url_multimedia = enlace

        if commit:
            multimedia.save()
        return multimedia


class FiltroDiscotecaForm(FormularioBootstrapMixin, forms.Form):
    q = forms.CharField(label="Buscar", required=False)
    ciudad = forms.ChoiceField(label="Ciudad", required=False, choices=[])
    zona = forms.ChoiceField(label="Zona", required=False, choices=[])
    genero = forms.ModelChoiceField(
        label="Género musical",
        queryset=GeneroMusical.objects.order_by("nombre_genero"),
        required=False,
        empty_label="Todos",
    )
    tipo_bebida = forms.CharField(
        label="Bebida o barra",
        required=False,
    )
    precio_maximo = forms.DecimalField(
        label="Precio máximo de entrada",
        required=False,
        min_value=0,
        decimal_places=2,
        max_digits=8,
    )
    ordenar = forms.ChoiceField(
        label="Ordenar por",
        required=False,
        choices=[
            ("", "Nombre A-Z"),
            ("popularidad", "Popularidad"),
            ("precio_menor", "Precio menor"),
            ("precio_mayor", "Precio mayor"),
        ],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        ciudades = Discoteca.objects.order_by("ciudad").values_list("ciudad", flat=True).distinct()
        zonas = Discoteca.objects.order_by("zona").values_list("zona", flat=True).distinct()

        self.fields["ciudad"].choices = [("", "Todas")] + [(ciudad, ciudad) for ciudad in ciudades if ciudad]
        self.fields["zona"].choices = [("", "Todas")] + [(zona, zona) for zona in zonas if zona]
        self.fields["tipo_bebida"].widget.attrs.update({
            "placeholder": "Ej. cerveza, whisky, cócteles, shots",
        })
