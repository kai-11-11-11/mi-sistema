import re

from django.core.exceptions import ValidationError


PATRON_SOLO_LETRAS = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s]+$")
PATRON_ALFANUMERICO_SIMPLE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\s]+$")
PATRON_CONTACTO = re.compile(r"^[1-9][0-9]{7,14}$")


def normalizar_espacios(valor):
    return " ".join(str(valor or "").strip().split())


def normalizar_numero_contacto(valor):
    texto = normalizar_espacios(valor)
    if not texto:
        return ""
    return re.sub(r"\D+", "", texto)


def validar_solo_letras(valor, nombre_campo="Este campo"):
    texto = normalizar_espacios(valor)
    if not texto:
        return texto
    if not PATRON_SOLO_LETRAS.fullmatch(texto):
        raise ValidationError(f"{nombre_campo} solo puede contener letras y espacios.")
    return texto


def validar_apodo_simple(valor, nombre_campo="Este campo"):
    texto = normalizar_espacios(valor)
    if not texto:
        return texto
    if not PATRON_ALFANUMERICO_SIMPLE.fullmatch(texto):
        raise ValidationError(f"{nombre_campo} solo puede contener letras, numeros y espacios.")
    return texto


def validar_alfanumerico_simple(valor, nombre_campo="Este campo"):
    texto = normalizar_espacios(valor)
    if not texto:
        return texto
    if not PATRON_ALFANUMERICO_SIMPLE.fullmatch(texto):
        raise ValidationError(f"{nombre_campo} solo puede contener letras, numeros y espacios.")
    return texto


def validar_numero_contacto(valor, nombre_campo="Este campo"):
    texto = normalizar_numero_contacto(valor)
    if not texto:
        return texto
    if not PATRON_CONTACTO.fullmatch(texto):
        raise ValidationError(
            f"{nombre_campo} debe contener solo numeros, no puede iniciar en 0 y debe tener entre 8 y 15 digitos."
        )
    return texto
