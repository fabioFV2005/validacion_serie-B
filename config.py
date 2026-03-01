"""
Configuración central del proyecto de validación de billetes bolivianos.
"""
import os

# ─── Rutas ───────────────────────────────────────────────────────────────────
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

# ─── Límites de subida ──────────────────────────────────────────────────────
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "tiff", "webp"}

# ─── Clave secreta (cambiar en producción) ───────────────────────────────────
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-cambiar-en-produccion")

# ─── OCR ─────────────────────────────────────────────────────────────────────
# EasyOCR se usa internamente (no necesita instalación externa).
# La primera ejecución descarga modelos (~100 MB) automáticamente.
