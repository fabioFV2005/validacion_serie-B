"""
Módulo de procesamiento OCR para billetes bolivianos.

Usa EasyOCR (deep learning) — NO necesita Tesseract instalado.
Mucho más preciso con fotos reales de billetes.

Pipeline:
  1. EasyOCR directo sobre imagen original.
  2. Respaldo con variantes OpenCV si no detecta.
  3. Recortes por regiones del billete.
  4. Ensamblaje: dígitos 8-9 + letra B → serial.
"""
import re
import cv2
import numpy as np
import easyocr

# ─── Reader EasyOCR (lazy, se crea una sola vez) ────────────────────────────
_reader = None


def _get_reader():
    """Inicializa EasyOCR solo la primera vez que se necesita."""
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["en"], gpu=False, verbose=False)
    return _reader


# ─── Regex ───────────────────────────────────────────────────────────────────
RE_8_9 = re.compile(r"\d{8,9}")
RE_DIGITOS = re.compile(r"\d+")


# ═══════════════════════════════════════════════════════════════════════════════
#  OCR
# ═══════════════════════════════════════════════════════════════════════════════

def _ocr(imagen: np.ndarray, solo_digitos: bool = False) -> list[str]:
    """
    Ejecuta EasyOCR sobre un array numpy (BGR o gris).
    """
    reader = _get_reader()
    allow = "0123456789" if solo_digitos else \
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "
    try:
        res = reader.readtext(imagen, detail=0, paragraph=False, allowlist=allow)
        return [t.strip() for t in res if t.strip()]
    except Exception:
        return []


# ═══════════════════════════════════════════════════════════════════════════════
#  PREPROCESAMIENTO
# ═══════════════════════════════════════════════════════════════════════════════

def _variantes(img_bgr: np.ndarray) -> list[np.ndarray]:
    """Genera variantes preprocesadas."""
    gris = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    out = []

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    c = clahe.apply(gris)

    # Otsu
    _, o = cv2.threshold(c, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out.append(o)

    # Adaptativa
    b = cv2.adaptiveThreshold(c, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                              cv2.THRESH_BINARY, 31, 10)
    out.append(cv2.medianBlur(b, 3))

    # CLAHE agresivo + Otsu
    c2 = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(4, 4)).apply(gris)
    _, o2 = cv2.threshold(c2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out.append(o2)

    # Inversión
    inv = cv2.bitwise_not(gris)
    ci = clahe.apply(inv)
    _, oi = cv2.threshold(ci, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out.append(oi)

    return out


def _recortes(img: np.ndarray) -> list[np.ndarray]:
    """Recorta zonas típicas donde va el serial en un billete."""
    h, w = img.shape[:2]
    r = []
    r.append(img[0:h//2, :])           # Superior
    r.append(img[h//2:, :])             # Inferior
    r.append(img[:, w//2:])             # Derecha
    r.append(img[:, 0:w//2])            # Izquierda
    r.append(img[0:h//2, w//2:])        # Sup derecho
    r.append(img[h//2:, 0:w//2])        # Inf izquierdo
    borde = max(int(h * 0.3), 50)
    r.append(img[0:borde, :])           # Borde superior
    r.append(img[h - borde:, :])        # Borde inferior
    return r


# ═══════════════════════════════════════════════════════════════════════════════
#  ENSAMBLAJE
# ═══════════════════════════════════════════════════════════════════════════════

def _extraer_numeros(textos: list[str]) -> list[str]:
    """Extrae secuencias de 8-9 dígitos, incluye unir fragmentos."""
    nums = set()
    for t in textos:
        s = re.sub(r"\s+", "", t)
        for m in RE_8_9.finditer(s):
            nums.add(m.group())
        # Unir fragmentos
        frags = RE_DIGITOS.findall(t)
        acc = ""
        for f in frags:
            acc += f
            if len(acc) >= 9:
                nums.add(acc[:9])
                nums.add(acc[:8])
                acc = ""
            elif len(acc) == 8:
                nums.add(acc)

    # Ordenar por frecuencia
    conteo = {}
    for t in textos:
        s = re.sub(r"\s+", "", t)
        for n in nums:
            if n in s:
                conteo[n] = conteo.get(n, 0) + 1
    return sorted(nums, key=lambda x: (conteo.get(x, 0), len(x)), reverse=True)


def _tiene_b(textos: list[str]) -> bool:
    """Detecta letra B cerca de dígitos o como texto separado."""
    hay_digitos_largos = False
    hay_b_sola = False

    for t in textos:
        u = t.upper().strip()
        # B junto a dígitos en el mismo texto
        if re.search(r"\d\s?B(?:\s|$|[^A-Z])", u):
            return True
        if "B" in u and re.search(r"\d{6,}", re.sub(r"\s", "", u)):
            return True
        if u.endswith("B") and re.search(r"\d{4,}", u):
            return True
        # B sola o como parte corta
        if u == "B" or u in ("B.", "(B)", "[B]"):
            hay_b_sola = True
        if re.search(r"\bB\b", u):
            hay_b_sola = True
        # Hay dígitos largos en algún texto?
        if re.search(r"\d{6,}", re.sub(r"\s", "", u)):
            hay_digitos_largos = True

    # B en un texto y dígitos en otro → serie válida
    return hay_b_sola and hay_digitos_largos


# ═══════════════════════════════════════════════════════════════════════════════
#  PIPELINE PRINCIPAL
# ═══════════════════════════════════════════════════════════════════════════════

def extraer_texto_ocr(ruta_imagen: str) -> str:
    """
    Extrae el número de serie de una imagen de billete boliviano.

    Usa EasyOCR (deep learning). Pipeline:
      1. OCR directo sobre la imagen original.
      2. Si no detecta, OCR sobre variantes preprocesadas.
      3. Si no detecta, OCR sobre recortes por zona.
      4. Ensamblar dígitos + letra B.

    Returns:
        Serial reconstruido (ej: "80000000 B") o texto crudo.
    """
    img = cv2.imread(ruta_imagen)
    if img is None:
        raise ValueError(f"No se pudo cargar la imagen: {ruta_imagen}")

    all_txt = []   # Textos alfanuméricos (para detectar B)
    all_num = []   # Textos solo dígitos

    # ── PASO 1: OCR directo sobre original ───────────────────
    all_txt.extend(_ocr(img, solo_digitos=False))
    all_num.extend(_ocr(img, solo_digitos=True))

    nums = _extraer_numeros(all_txt + all_num)
    if nums and _tiene_b(all_txt):
        return f"{nums[0]} B"

    # ── PASO 2: Variantes preprocesadas ──────────────────────
    for v in _variantes(img):
        # Convertir a 3 canales para EasyOCR
        v3 = cv2.cvtColor(v, cv2.COLOR_GRAY2BGR)
        all_txt.extend(_ocr(v3, solo_digitos=False))
        all_num.extend(_ocr(v3, solo_digitos=True))

    nums = _extraer_numeros(all_txt + all_num)
    if nums and _tiene_b(all_txt):
        return f"{nums[0]} B"

    # ── PASO 3: Recortes por zona ────────────────────────────
    for rec in _recortes(img):
        all_txt.extend(_ocr(rec, solo_digitos=False))
        all_num.extend(_ocr(rec, solo_digitos=True))

        nums = _extraer_numeros(all_txt + all_num)
        if nums and _tiene_b(all_txt):
            return f"{nums[0]} B"

    # ── PASO 4: Recortes + variantes ─────────────────────────
    for rec in _recortes(img):
        for v in _variantes(rec):
            v3 = cv2.cvtColor(v, cv2.COLOR_GRAY2BGR)
            all_txt.extend(_ocr(v3, solo_digitos=False))
            all_num.extend(_ocr(v3, solo_digitos=True))

        nums = _extraer_numeros(all_txt + all_num)
        if nums:
            break

    # ── Resultado final ──────────────────────────────────────
    nums = _extraer_numeros(all_txt + all_num)
    b = _tiene_b(all_txt)

    if nums:
        return f"{nums[0]} B" if b else nums[0]

    return " ".join(all_txt + all_num)
