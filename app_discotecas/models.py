import re
from decimal import Decimal
from urllib.parse import parse_qs, urlparse

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from app_duenos.models import Dueno


class GeneroMusical(models.Model):
    id_genero_musical = models.AutoField(primary_key=True)
    nombre_genero = models.CharField(max_length=80, unique=True)

    class Meta:
        db_table = "generos_musicales"
        ordering = ["nombre_genero"]

    def __str__(self):
        return self.nombre_genero


class Discoteca(models.Model):
    id_discoteca = models.AutoField(primary_key=True)
    dueno = models.ForeignKey(
        Dueno,
        on_delete=models.CASCADE,
        db_column="id_dueno",
        related_name="discotecas",
    )
    nombre_discoteca = models.CharField(max_length=150)
    url_logo = models.CharField(max_length=255, blank=True)
    encuadre_logo_x = models.PositiveSmallIntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    encuadre_logo_y = models.PositiveSmallIntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    descripcion = models.TextField(blank=True)
    bebidas_ofrecidas = models.TextField(blank=True)
    ciudad = models.CharField(max_length=80)
    zona = models.CharField(max_length=80)
    direccion = models.CharField(max_length=200)
    referencia_direccion = models.CharField(max_length=255, blank=True)
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    telefono_contacto = models.CharField(max_length=30, blank=True)
    whatsapp_contacto = models.CharField(max_length=30, blank=True)
    precio_entrada = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
        null=True,
        blank=True,
    )
    hora_apertura = models.TimeField(null=True, blank=True)
    hora_cierre = models.TimeField(null=True, blank=True)
    generos_musicales = models.ManyToManyField(
        GeneroMusical,
        through="DiscotecaGeneroMusical",
        related_name="discotecas",
        blank=True,
    )

    class Meta:
        db_table = "discotecas"
        ordering = ["nombre_discoteca"]

    def __str__(self):
        return self.nombre_discoteca

    @property
    def precio_entrada_mostrable(self):
        return self.precio_entrada if self.precio_entrada is not None else "No definido"

    @staticmethod
    def _parsear_lista_texto(valor, limite=10):
        texto = str(valor or "").strip()
        if not texto:
            return []

        items = []
        vistos = set()
        for fragmento in re.split(r"[,;\n/|]+", texto):
            limpio = " ".join(fragmento.split()).strip(" .-")
            clave = limpio.lower()
            if not limpio or clave in vistos:
                continue
            vistos.add(clave)
            items.append(limpio)
            if len(items) >= limite:
                break
        return items

    @property
    def bebidas_lista(self):
        return self._parsear_lista_texto(self.bebidas_ofrecidas)

    @staticmethod
    def _normalizar_numero_contacto(valor, usar_prefijo_bolivia=False):
        texto = str(valor or "").strip()
        if not texto:
            return ""

        solo_digitos = re.sub(r"\D", "", texto)
        if usar_prefijo_bolivia and len(solo_digitos) == 8:
            solo_digitos = f"591{solo_digitos}"

        return solo_digitos

    @property
    def telefono_enlace(self):
        numero = self._normalizar_numero_contacto(self.telefono_contacto, usar_prefijo_bolivia=True)
        return f"tel:+{numero}" if numero else ""

    @property
    def whatsapp_enlace(self):
        numero = self._normalizar_numero_contacto(self.whatsapp_contacto, usar_prefijo_bolivia=True)
        return f"https://wa.me/{numero}" if numero else ""


class ConfiguracionPaginaDiscoteca(models.Model):
    discoteca = models.OneToOneField(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        primary_key=True,
        related_name="configuracion",
    )
    color_primario = models.CharField(max_length=20, default="#0d6efd")
    color_secundario = models.CharField(max_length=20, default="#198754")
    color_fondo = models.CharField(max_length=20, default="#ffffff")
    color_texto = models.CharField(max_length=20, default="#212529")
    estilo_borde = models.CharField(max_length=30, default="redondeado")
    mostrar_eventos = models.BooleanField(default=True)
    mostrar_promociones = models.BooleanField(default=True)
    mostrar_galeria = models.BooleanField(default=True)

    class Meta:
        db_table = "configuracion_pagina_discoteca"

    def __str__(self):
        return f"Configuración de {self.discoteca.nombre_discoteca}"


class DiscotecaGeneroMusical(models.Model):
    pk = models.CompositePrimaryKey("discoteca_id", "genero_musical_id")
    discoteca = models.ForeignKey(Discoteca, on_delete=models.CASCADE, db_column="id_discoteca")
    genero_musical = models.ForeignKey(
        GeneroMusical,
        on_delete=models.CASCADE,
        db_column="id_genero_musical",
    )

    class Meta:
        db_table = "discoteca_genero_musical"
        unique_together = ("discoteca", "genero_musical")


class MultimediaDiscoteca(models.Model):
    TIPO_IMAGEN = "imagen"
    TIPO_VIDEO = "video"
    TIPOS_MULTIMEDIA = [
        (TIPO_IMAGEN, "Imagen"),
        (TIPO_VIDEO, "Video"),
    ]

    id_multimedia = models.AutoField(primary_key=True)
    discoteca = models.ForeignKey(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        related_name="multimedia",
    )
    tipo_multimedia = models.CharField(max_length=20, choices=TIPOS_MULTIMEDIA, default=TIPO_IMAGEN)
    titulo_multimedia = models.CharField(max_length=120)
    url_multimedia = models.CharField(max_length=255)
    es_portada = models.BooleanField(default=False)
    orden_visualizacion = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "multimedia_discoteca"
        ordering = ["orden_visualizacion", "id_multimedia"]

    def __str__(self):
        return self.titulo_multimedia

    @property
    def es_video_embed(self):
        url = (self.url_multimedia or "").lower()
        return any(portal in url for portal in ["youtube.com", "youtu.be", "vimeo.com"])

    @property
    def es_video_archivo(self):
        url = (self.url_multimedia or "").lower()
        return self.tipo_multimedia == self.TIPO_VIDEO and not self.es_video_embed

    @property
    def youtube_video_id(self):
        url = (self.url_multimedia or "").strip()
        if not url:
            return ""

        datos = urlparse(url)
        host = (datos.netloc or "").lower()
        path = datos.path.strip("/")

        if "youtu.be" in host:
            return path.split("/")[0]

        if "youtube.com" in host:
            if path == "watch":
                return parse_qs(datos.query).get("v", [""])[0]
            if path.startswith("embed/"):
                return path.split("/", 1)[1]
            if path.startswith("shorts/"):
                return path.split("/", 1)[1]

        return ""

    @property
    def vimeo_video_id(self):
        url = (self.url_multimedia or "").strip()
        if not url:
            return ""

        datos = urlparse(url)
        host = (datos.netloc or "").lower()
        path = datos.path.strip("/")

        if "vimeo.com" not in host:
            return ""

        coincidencia = re.search(r"(\d+)", path)
        return coincidencia.group(1) if coincidencia else ""

    @property
    def url_multimedia_embed(self):
        if self.youtube_video_id:
            video_id = self.youtube_video_id
            return (
                f"https://www.youtube.com/embed/{video_id}"
                f"?autoplay=1&mute=1&playsinline=1&rel=0&loop=1&playlist={video_id}"
            )

        if self.vimeo_video_id:
            video_id = self.vimeo_video_id
            return (
                f"https://player.vimeo.com/video/{video_id}"
                "?autoplay=1&muted=1&playsinline=1&title=0&byline=0&portrait=0"
            )

        return self.url_multimedia

    @property
    def url_multimedia_miniatura(self):
        if self.youtube_video_id:
            return f"https://img.youtube.com/vi/{self.youtube_video_id}/hqdefault.jpg"
        return ""

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.es_portada:
            MultimediaDiscoteca.objects.filter(discoteca=self.discoteca).exclude(
                id_multimedia=self.id_multimedia
            ).update(es_portada=False)


class ImagenCatalogoDiscoteca(models.Model):
    id_imagen_catalogo = models.AutoField(primary_key=True)
    discoteca = models.ForeignKey(
        Discoteca,
        on_delete=models.CASCADE,
        db_column="id_discoteca",
        related_name="catalogo_imagenes",
    )
    url_imagen = models.CharField(max_length=255)
    orden_visualizacion = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "catalogo_imagenes_discoteca"
        ordering = ["orden_visualizacion", "id_imagen_catalogo"]

    def __str__(self):
        return f"Catalogo {self.discoteca.nombre_discoteca} #{self.id_imagen_catalogo}"
