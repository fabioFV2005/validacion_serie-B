"""
Módulo de validación de números de serie de billetes bolivianos.

Contiene los rangos prohibidos oficiales de la Serie B y la lógica
para determinar si un billete es válido, inválido o no reconocido.
"""
import re

# ─── Regex para número de serie boliviano ────────────────────────────────────
# 8 o 9 dígitos numéricos + espacio opcional + letra final obligatoria
SERIAL_PATTERN = re.compile(r"(\d{8,9})\s?([A-Z])")
# Fallback: solo dígitos de 8-9 caracteres (cuando OCR no detecta letra)
SOLO_DIGITOS_PATTERN = re.compile(r"(\d{8,9})")

# ─── Rangos prohibidos por denominación (Serie B) ────────────────────────────
# Cada rango es una tupla (inicio, fin) inclusive.
RANGOS_PROHIBIDOS = {
    "Bs50": [
        (67250001, 67700000),
        (69050001, 69500000),
        (69500001, 69950000),
        (69950001, 70400000),
        (70400001, 70850000),
        (70850001, 71300000),
        (76310012, 85139995),
        (86400001, 86850000),
        (90900001, 91350000),
        (91800001, 92250000),
    ],
    "Bs20": [
        (87280145, 91646549),
        (96650001, 97100000),
        (99800001, 100250000),
        (100250001, 100700000),
        (109250001, 109700000),
        (110600001, 111050000),
        (111050001, 111500000),
        (111950001, 112400000),
        (112400001, 112850000),
        (112850001, 113300000),
        (114200001, 114650000),
        (114650001, 115100000),
        (115100001, 115550000),
        (118700001, 119150000),
        (119150001, 119600000),
        (120500001, 120950000),
    ],
    "Bs10": [
        (77100001, 77550000),
        (78000001, 78450000),
        (78900001, 96350000),
        (96350001, 96800000),
        (96800001, 97250000),
        (98150001, 98600000),
        (104900001, 105350000),
        (105350001, 105800000),
        (106700001, 107150000),
        (107600001, 108050000),
        (108050001, 108500000),
        (109400001, 109850000),
    ],
}

# Lista plana de todos los rangos (sin importar denominación)
TODOS_LOS_RANGOS = []
for rangos in RANGOS_PROHIBIDOS.values():
    TODOS_LOS_RANGOS.extend(rangos)


def extraer_serie(texto: str) -> dict | None:
    """
    Busca un número de serie válido en el texto proporcionado.

    Estrategia:
      1. Buscar patrón completo: 8-9 dígitos + letra.
      2. Si no se encuentra, buscar solo 8-9 dígitos (fallback OCR).

    Args:
        texto: cadena de texto (puede venir del OCR o de input manual).

    Returns:
        dict con 'numero_completo', 'parte_numerica', 'letra', 'numero_int'
        o None si no se encontró un patrón válido.
    """
    # Limpiar texto: quitar saltos de línea, tabs, espacios extra
    texto_limpio = " ".join(texto.strip().split())

    # Intento 1: patrón completo (dígitos + letra)
    match = SERIAL_PATTERN.search(texto_limpio)
    if match:
        parte_numerica = match.group(1)
        letra = match.group(2)
        return {
            "numero_completo": f"{parte_numerica} {letra}",
            "parte_numerica": parte_numerica,
            "letra": letra,
            "numero_int": int(parte_numerica),
        }

    # Intento 2: solo dígitos (sin letra detectada)
    # Útil cuando el OCR reconstruyó el serial sin la letra
    match_digitos = SOLO_DIGITOS_PATTERN.search(texto_limpio)
    if match_digitos:
        parte_numerica = match_digitos.group(1)
        return {
            "numero_completo": parte_numerica,
            "parte_numerica": parte_numerica,
            "letra": None,
            "numero_int": int(parte_numerica),
        }

    return None


def verificar_rango_prohibido(numero: int) -> dict:
    """
    Verifica si un número cae dentro de algún rango prohibido.

    Args:
        numero: parte numérica del serial como entero.

    Returns:
        dict con 'prohibido' (bool) y 'denominacion' (str o None).
    """
    for denominacion, rangos in RANGOS_PROHIBIDOS.items():
        for inicio, fin in rangos:
            if inicio <= numero <= fin:
                return {
                    "prohibido": True,
                    "denominacion": denominacion,
                    "rango": f"{inicio}-{fin}",
                }
    return {"prohibido": False, "denominacion": None, "rango": None}


def validar_serial(texto: str) -> dict:
    """
    Pipeline completo de validación:
    1) Extraer número de serie.
    2) Confirmar que termina en B.
    3) Verificar contra rangos prohibidos.
    4) Retornar resultado claro.

    Args:
        texto: cadena con el posible número de serie.

    Returns:
        dict con 'status', 'mensaje', 'detalle' y datos adicionales.
    """
    serie = extraer_serie(texto)

    # No se detectó patrón de serie
    if serie is None:
        return {
            "status": "no_detectado",
            "mensaje": "No se detectó número de serie válido",
            "detalle": "No se encontró un patrón de 8-9 dígitos.",
            "serie": None,
        }

    # Si no se detectó letra (solo dígitos del OCR)
    # Se informa al usuario que no se pudo determinar la serie
    if serie["letra"] is None:
        # Aún así verificar contra rangos prohibidos por si cae en alguno
        resultado_rango = verificar_rango_prohibido(serie["numero_int"])
        if resultado_rango["prohibido"]:
            return {
                "status": "prohibido",
                "mensaje": "Billete Serie B sin valor legal",
                "detalle": (
                    f"Se detectaron los dígitos {serie['parte_numerica']}. "
                    f"No se identificó la letra de serie, pero el número cae "
                    f"dentro del rango prohibido {resultado_rango['rango']} "
                    f"({resultado_rango['denominacion']}). "
                    f"Verifique manualmente si es Serie B."
                ),
                "serie": serie["numero_completo"],
                "denominacion": resultado_rango["denominacion"],
                "rango": resultado_rango["rango"],
            }
        return {
            "status": "no_detectado",
            "mensaje": "No se detectó la letra de serie",
            "detalle": (
                f"Se encontraron los dígitos {serie['parte_numerica']} "
                f"pero no se pudo identificar la letra de serie (B, C, etc.). "
                f"Ingrese el número completo manualmente."
            ),
            "serie": serie["numero_completo"],
        }

    # Verificar que la letra final sea B
    if serie["letra"] != "B":
        return {
            "status": "no_serie_b",
            "mensaje": "Billete válido",
            "detalle": f"El número {serie['numero_completo']} no pertenece a la Serie B. "
                       f"Serie detectada: {serie['letra']}.",
            "serie": serie["numero_completo"],
        }

    # Es Serie B → verificar rangos prohibidos
    resultado_rango = verificar_rango_prohibido(serie["numero_int"])

    if resultado_rango["prohibido"]:
        return {
            "status": "prohibido",
            "mensaje": "Billete Serie B sin valor legal",
            "detalle": (
                f"El número {serie['numero_completo']} se encuentra dentro del "
                f"rango prohibido {resultado_rango['rango']} "
                f"de la denominación {resultado_rango['denominacion']}."
            ),
            "serie": serie["numero_completo"],
            "denominacion": resultado_rango["denominacion"],
            "rango": resultado_rango["rango"],
        }

    return {
        "status": "valido",
        "mensaje": "Billete válido",
        "detalle": (
            f"El número {serie['numero_completo']} pertenece a la Serie B "
            f"pero NO se encuentra en los rangos prohibidos."
        ),
        "serie": serie["numero_completo"],
    }
