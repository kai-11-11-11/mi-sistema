import unicodedata


CATALOGO_GENEROS = {
    "cumbia": {
        "monograma": "CU",
        "descripcion": "Ritmo popular, bailable y cercano para una noche intensa y alegre.",
        "detalle": "Ideal para publico amplio y energia colectiva en pista.",
        "color_1": "#ff8a5c",
        "color_2": "#ffcf71",
        "acento": "#6f2400",
    },
    "reggaeton": {
        "monograma": "RG",
        "descripcion": "Beat urbano, pegajoso y directo para noches de alta rotacion.",
        "detalle": "Muy fuerte para fiestas actuales, perreo y ambiente comercial.",
        "color_1": "#ff5f6d",
        "color_2": "#ffc371",
        "acento": "#5a1018",
    },
    "electronica": {
        "monograma": "EL",
        "descripcion": "Sonido inmersivo, nocturno y dinamico para experiencias mas intensas.",
        "detalle": "Funciona muy bien con visuales, luces y DJs invitados.",
        "color_1": "#36d1dc",
        "color_2": "#5b86e5",
        "acento": "#082449",
    },
    "salsa": {
        "monograma": "SA",
        "descripcion": "Calidez latina, baile en pareja y ambiente elegante pero festivo.",
        "detalle": "Perfecta para publico social, adulto y noches de baile clasico.",
        "color_1": "#ff7b54",
        "color_2": "#ffb26b",
        "acento": "#5d2103",
    },
    "bachata": {
        "monograma": "BA",
        "descripcion": "Sensual, romantica y cercana para crear una pista mas emocional.",
        "detalle": "Muy util cuando buscas noches con conexion y baile de pareja.",
        "color_1": "#d66efd",
        "color_2": "#7f7fd5",
        "acento": "#2f1257",
    },
    "rock": {
        "monograma": "RK",
        "descripcion": "Personalidad fuerte, sonido crudo y una identidad muy marcada.",
        "detalle": "Encaja con propuestas alternativas, tributos y publico fiel.",
        "color_1": "#434343",
        "color_2": "#000000",
        "acento": "#ffffff",
    },
    "pop latino": {
        "monograma": "PL",
        "descripcion": "Versatil, conocido y facil de disfrutar para grupos mixtos.",
        "detalle": "Buena opcion para noches comerciales y playlists amplias.",
        "color_1": "#f7971e",
        "color_2": "#ffd200",
        "acento": "#583700",
    },
    "folclore fusion": {
        "monograma": "FF",
        "descripcion": "Identidad local con mezcla moderna para una propuesta diferenciada.",
        "detalle": "Muy util para discotecas con sello paceño, cultural o experimental.",
        "color_1": "#11998e",
        "color_2": "#38ef7d",
        "acento": "#083e38",
    },
}


CATALOGO_BEBIDAS = {
    "cerveza": {
        "monograma": "CV",
        "descripcion": "Consumo social rapido y accesible para grupos grandes.",
        "detalle": "Muy fuerte para promociones, combos y noches de volumen.",
        "color_1": "#f8b500",
        "color_2": "#fce38a",
        "acento": "#5f4300",
    },
    "whisky": {
        "monograma": "WK",
        "descripcion": "Percepcion premium, mesa elegante y consumo de ticket alto.",
        "detalle": "Ideal para zonas VIP y propuestas mas sofisticadas.",
        "color_1": "#8e6f3e",
        "color_2": "#d9a441",
        "acento": "#261807",
    },
    "vodka": {
        "monograma": "VD",
        "descripcion": "Versatil para mezclas, shots y cocteleria de alta rotacion.",
        "detalle": "Se adapta bien a promociones con energizantes y sabores.",
        "color_1": "#7bdff2",
        "color_2": "#b2f7ef",
        "acento": "#0f4055",
    },
    "ron": {
        "monograma": "RN",
        "descripcion": "Calido, intenso y perfecto para tragos dulces o clasicos.",
        "detalle": "Va bien con ambientes tropicales o latinos.",
        "color_1": "#9d4edd",
        "color_2": "#e0aaff",
        "acento": "#2f1149",
    },
    "tequila": {
        "monograma": "TQ",
        "descripcion": "Energia alta, shots y momentos de celebracion visible.",
        "detalle": "Muy fuerte para noches de grupos y activaciones en barra.",
        "color_1": "#f6d365",
        "color_2": "#fda085",
        "acento": "#6a3205",
    },
    "cocteles": {
        "monograma": "CK",
        "descripcion": "Visualmente atractivos y clave para una barra con personalidad.",
        "detalle": "Aportan identidad, fotos y mayor recordacion del local.",
        "color_1": "#ff9a9e",
        "color_2": "#fad0c4",
        "acento": "#622c35",
    },
    "energizantes": {
        "monograma": "EN",
        "descripcion": "Potencian mezclas y conectan con un publico joven y activo.",
        "detalle": "Frecuentes en combos nocturnos y bebidas de pista.",
        "color_1": "#43e97b",
        "color_2": "#38f9d7",
        "acento": "#04382e",
    },
    "shots": {
        "monograma": "SH",
        "descripcion": "Venta rapida, divertida y facil de activar con grupos.",
        "detalle": "Perfectos para dinamizar la barra y promociones cortas.",
        "color_1": "#fa709a",
        "color_2": "#fee140",
        "acento": "#5e0e2a",
    },
}


def normalizar_clave(nombre):
    texto = unicodedata.normalize("NFKD", str(nombre or ""))
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return " ".join(texto.lower().strip().split())


def obtener_meta_catalogo(nombre, tipo):
    catalogo = CATALOGO_GENEROS if tipo == "genero" else CATALOGO_BEBIDAS
    clave = normalizar_clave(nombre)
    es_destacado = clave in catalogo
    base = catalogo.get(
        clave,
        {
            "monograma": (str(nombre or "XX")[:2]).upper(),
            "descripcion": "Elemento destacado del catalogo de esta discoteca.",
            "detalle": "Puedes personalizar visualmente esta experiencia desde el panel.",
            "color_1": "#1d3557",
            "color_2": "#457b9d",
            "acento": "#ffffff",
        },
    )
    return {
        "nombre": nombre,
        "monograma": base["monograma"],
        "descripcion": base["descripcion"],
        "detalle": base["detalle"],
        "color_1": base["color_1"],
        "color_2": base["color_2"],
        "acento": base["acento"],
        "clave": clave,
        "es_destacado": es_destacado,
    }


def construir_opciones_catalogo(queryset, seleccionados, tipo, input_name):
    ids_seleccionados = set()
    for item in seleccionados:
        try:
            ids_seleccionados.add(int(item))
        except (TypeError, ValueError):
            continue
    opciones = []

    for objeto in queryset:
        meta = obtener_meta_catalogo(str(objeto), tipo)
        opciones.append(
            {
                "id": objeto.pk,
                "nombre": meta["nombre"],
                "monograma": meta["monograma"],
                "descripcion": meta["descripcion"],
                "detalle": meta["detalle"],
                "color_1": meta["color_1"],
                "color_2": meta["color_2"],
                "acento": meta["acento"],
                "clave": meta["clave"],
                "es_destacado": meta["es_destacado"],
                "seleccionado": objeto.pk in ids_seleccionados,
                "input_name": input_name,
            }
        )

    return opciones


def construir_tarjetas_catalogo(queryset, tipo):
    return [
        {
            **obtener_meta_catalogo(str(objeto), tipo),
            "id": objeto.pk,
        }
        for objeto in queryset
    ]


def construir_tarjetas_libres(items, tipo):
    tarjetas = []
    for indice, item in enumerate(items, start=1):
        tarjetas.append(
            {
                **obtener_meta_catalogo(str(item), tipo),
                "id": indice,
            }
        )
    return tarjetas


def clasificar_opciones_catalogo(opciones):
    opciones_destacadas = [opcion for opcion in opciones if opcion.get("es_destacado")]
    opciones_abiertas = [opcion for opcion in opciones if not opcion.get("es_destacado")]
    return opciones_destacadas, opciones_abiertas
