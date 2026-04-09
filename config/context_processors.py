from app_duenos.sesiones import obtener_dueno_autenticado


def dueno_autenticado(request):
    return {"dueno_autenticado": obtener_dueno_autenticado(request)}

