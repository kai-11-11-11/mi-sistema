import re
import mimetypes
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, quote_plus, unquote, urlparse

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.utils.text import slugify


PATRONES_COORDENADAS = [
    re.compile(r"@(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)"),
    re.compile(r"!3d(-?\d+(?:\.\d+)?)!4d(-?\d+(?:\.\d+)?)"),
    re.compile(r"[?&]q=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)"),
    re.compile(r"[?&]ll=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)"),
]

CIUDADES_REFERENCIA = ["La Paz", "El Alto"]
PALABRAS_ZONA = {
    "sopocachi",
    "san miguel",
    "obrajes",
    "calacoto",
    "miraflores",
    "achumani",
    "seguencoma",
    "villa fatima",
    "villa victoria",
    "ceja",
    "ciudad satelite",
    "villa dolores",
    "senkata",
    "16 de julio",
    "avenida 6 de marzo",
}

EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".svg"}
EXTENSIONES_VIDEO = {".mp4", ".webm", ".ogg", ".mov", ".m4v"}
TIPOS_MIME_IMAGEN = ("image/",)
TIPOS_MIME_VIDEO = ("video/",)


def guardar_archivo_subido(archivo, carpeta):
    nombre_original = Path(archivo.name)
    nombre_base = slugify(nombre_original.stem) or "archivo"
    extension = nombre_original.suffix.lower()
    ruta = default_storage.save(f"{carpeta}/{nombre_base}{extension}", archivo)
    return f"{settings.MEDIA_URL}{ruta}".replace("\\", "/")


def _validar_archivo_por_tipo(archivo, extensiones_validas, prefijos_mime_validos, mensaje_error):
    if not archivo:
        return archivo

    extension = Path(getattr(archivo, "name", "")).suffix.lower()
    if extension not in extensiones_validas:
        raise ValidationError(mensaje_error)

    content_type = (getattr(archivo, "content_type", "") or "").lower().strip()
    if not content_type:
        content_type = (mimetypes.guess_type(getattr(archivo, "name", ""))[0] or "").lower()

    if content_type and content_type != "application/octet-stream":
        if not any(content_type.startswith(prefijo) for prefijo in prefijos_mime_validos):
            raise ValidationError(mensaje_error)

    return archivo


def validar_archivo_imagen(archivo):
    return _validar_archivo_por_tipo(
        archivo,
        EXTENSIONES_IMAGEN,
        TIPOS_MIME_IMAGEN,
        "Solo se permiten archivos de imagen validos: JPG, PNG, WEBP, GIF, AVIF o SVG.",
    )


def validar_archivo_video(archivo):
    return _validar_archivo_por_tipo(
        archivo,
        EXTENSIONES_VIDEO,
        TIPOS_MIME_VIDEO,
        "Solo se permiten archivos de video validos: MP4, WEBM, OGG, MOV o M4V.",
    )


def extraer_coordenadas_google_maps(enlace):
    if not enlace:
        return None, None

    enlace = enlace.strip()
    for patron in PATRONES_COORDENADAS:
        coincidencia = patron.search(enlace)
        if coincidencia:
            return coincidencia.group(1), coincidencia.group(2)

    return None, None


def _limpiar_fragmento_maps(texto):
    if not texto:
        return ""

    texto = unquote(str(texto)).replace("+", " ")
    texto = re.sub(r"/+", " ", texto)
    texto = re.sub(r"\s+", " ", texto)
    texto = texto.strip(" ,")
    return texto


def _obtener_consulta_google_maps(enlace):
    if not enlace:
        return ""

    datos = urlparse(enlace.strip())
    consulta = parse_qs(datos.query)

    for llave in ["query", "q", "destination", "daddr"]:
        valor = consulta.get(llave, [""])[0]
        if valor and not re.fullmatch(r"-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?", valor.strip()):
            return _limpiar_fragmento_maps(valor)

    path = _limpiar_fragmento_maps(datos.path)
    if "/place/" in datos.path:
        segmento = datos.path.split("/place/", 1)[1].split("/", 1)[0]
        return _limpiar_fragmento_maps(segmento)
    if "/search/" in datos.path:
        segmento = datos.path.split("/search/", 1)[1].split("/", 1)[0]
        return _limpiar_fragmento_maps(segmento)
    if "/dir/" in datos.path:
        partes = [parte for parte in path.split(" ") if parte]
        if partes:
            return " ".join(partes[-6:])

    return ""


def _detectar_ciudad(consulta):
    texto = (consulta or "").lower()
    for ciudad in CIUDADES_REFERENCIA:
        if ciudad.lower() in texto:
            return ciudad
    return ""


def _parece_direccion(texto):
    texto = (texto or "").lower()
    if not texto:
        return False
    return bool(re.search(r"\d|#|av\.|avenida|calle|zona|nro|numero|pasaje", texto))


def _detectar_zona(partes, ciudad):
    if not ciudad:
        return ""

    ciudad_norm = ciudad.lower()
    indice_ciudad = -1
    for indice, parte in enumerate(partes):
        if ciudad_norm in parte.lower():
            indice_ciudad = indice
            break

    candidatas = []
    if indice_ciudad > 0:
        candidatas.append(partes[indice_ciudad - 1])
    candidatas.extend(partes)

    for candidata in candidatas:
        texto = candidata.strip()
        if not texto:
            continue
        texto_norm = texto.lower()
        if any(zona in texto_norm for zona in PALABRAS_ZONA):
            return texto
        if texto_norm in {ciudad_norm, "bolivia"}:
            continue
        if not _parece_direccion(texto) and len(texto.split()) <= 4:
            return texto

    return ""


def _expandir_enlace_corto(enlace):
    if not enlace:
        return enlace

    enlace = enlace.strip()
    if "maps.app.goo.gl" not in enlace.lower():
        return enlace

    try:
        req = urllib.request.Request(enlace, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as respuesta:
            return respuesta.geturl() or enlace
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError):
        return enlace


def extraer_datos_google_maps(enlace):
    enlace_original = enlace or ""
    enlace_expandido = _expandir_enlace_corto(enlace_original)
    consulta = _obtener_consulta_google_maps(enlace_expandido)
    latitud, longitud = extraer_coordenadas_google_maps(enlace_expandido)

    if not consulta and not (latitud and longitud):
        return {
            "consulta": "",
            "direccion": "",
            "ciudad": "",
            "zona": "",
            "referencia": "",
            "latitud": latitud,
            "longitud": longitud,
            "es_enlace_corto": "maps.app.goo.gl" in (enlace_original or "").lower(),
        }

    partes = [parte.strip() for parte in consulta.split(",") if parte.strip()]
    ciudad = _detectar_ciudad(consulta)
    zona = _detectar_zona(partes, ciudad)

    direccion = ""
    if partes:
        direccion = partes[0]
        if len(partes) > 1 and _parece_direccion(f"{partes[0]}, {partes[1]}") and ciudad and partes[1] != ciudad:
            direccion = f"{partes[0]}, {partes[1]}"
    elif consulta:
        direccion = consulta

    referencia = consulta if consulta and consulta != direccion else ""

    return {
        "consulta": consulta,
        "direccion": direccion,
        "ciudad": ciudad,
        "zona": zona,
        "referencia": referencia,
        "latitud": latitud,
        "longitud": longitud,
        "es_enlace_corto": "maps.app.goo.gl" in (enlace_original or "").lower(),
    }


def construir_consulta_google_maps(*partes):
    valores = [str(parte).strip() for parte in partes if parte]
    return ", ".join(valores)


def construir_url_google_maps(*partes, latitud=None, longitud=None):
    if latitud and longitud:
        return f"https://www.google.com/maps/search/?api=1&query={latitud},{longitud}"

    consulta = construir_consulta_google_maps(*partes)
    if not consulta:
        return ""
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(consulta)}"


def construir_url_embed_google_maps(*partes, latitud=None, longitud=None):
    if latitud and longitud:
        return f"https://maps.google.com/maps?q={latitud},{longitud}&z=15&output=embed"

    consulta = construir_consulta_google_maps(*partes)
    if not consulta:
        return ""
    return f"https://maps.google.com/maps?q={quote_plus(consulta)}&z=15&output=embed"


def es_enlace_externo(url):
    if not url:
        return False
    datos = urlparse(url)
    return datos.scheme in {"http", "https"}
