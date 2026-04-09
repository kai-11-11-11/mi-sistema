import os
from pathlib import Path


VALORES_VERDADEROS = {"1", "true", "yes", "on", "si", "sí"}


def cargar_dotenv(base_dir):
    ruta_env = Path(base_dir) / ".env"
    if not ruta_env.exists():
        return

    for linea in ruta_env.read_text(encoding="utf-8").splitlines():
        contenido = linea.strip()
        if not contenido or contenido.startswith("#") or "=" not in contenido:
            continue
        clave, valor = contenido.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


def obtener_variable(nombre, default=None, cast=str):
    valor = os.environ.get(nombre, default)
    if valor is None:
        return None

    if cast is bool:
        return str(valor).strip().lower() in VALORES_VERDADEROS
    if cast is list:
        return [item.strip() for item in str(valor).split(",") if item.strip()]
    return cast(valor)

