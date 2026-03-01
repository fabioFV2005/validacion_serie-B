"""
Aplicación Flask para validar números de serie de billetes bolivianos.

Endpoints:
  GET  /             → Interfaz web principal.
  POST /api/validate → API JSON (acepta imagen o texto).
"""
import os
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from config import (
    UPLOAD_FOLDER,
    MAX_CONTENT_LENGTH,
    ALLOWED_EXTENSIONS,
    SECRET_KEY,
)
from validators.serial_validator import validar_serial
from validators.ocr_processor import extraer_texto_ocr

# ─── Inicialización ─────────────────────────────────────────────────────────
app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

# Asegurar que existe la carpeta de uploads
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ─── Helpers ─────────────────────────────────────────────────────────────────
def extension_permitida(nombre_archivo: str) -> bool:
    """Verifica si la extensión del archivo es permitida."""
    return (
        "." in nombre_archivo
        and nombre_archivo.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# ─── Rutas ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    """Renderiza la interfaz web principal."""
    return render_template("index.html")


@app.route("/api/validate", methods=["POST"])
def api_validate():
    """
    Endpoint de validación.

    Acepta dos modos:
      1. JSON con campo "serial" → validación directa por texto.
      2. Formulario multipart con campo "image" → extracción OCR + validación.

    Returns:
        JSON con el resultado de la validación.
    """
    # ── Modo 1: Validación por texto directo ─────────────────────────────
    if request.is_json:
        data = request.get_json()
        serial_text = data.get("serial", "").strip()
        if not serial_text:
            return jsonify({
                "error": True,
                "mensaje": "No se proporcionó número de serie.",
            }), 400

        resultado = validar_serial(serial_text)
        return jsonify(resultado)

    # ── Modo 2: Validación por imagen ────────────────────────────────────
    # Revisa si viene serial como campo de formulario (input text)
    serial_text = request.form.get("serial", "").strip()
    if serial_text:
        resultado = validar_serial(serial_text)
        return jsonify(resultado)

    # Procesar archivo de imagen
    if "image" not in request.files:
        return jsonify({
            "error": True,
            "mensaje": "No se proporcionó imagen ni número de serie.",
        }), 400

    archivo = request.files["image"]

    if archivo.filename == "":
        return jsonify({
            "error": True,
            "mensaje": "Archivo vacío.",
        }), 400

    if not extension_permitida(archivo.filename):
        return jsonify({
            "error": True,
            "mensaje": "Extensión de archivo no permitida. "
                       "Use: png, jpg, jpeg, bmp, tiff, webp.",
        }), 400

    # Guardar temporalmente
    nombre_seguro = secure_filename(archivo.filename)
    ruta_archivo = os.path.join(app.config["UPLOAD_FOLDER"], nombre_seguro)

    try:
        archivo.save(ruta_archivo)

        # Extraer texto con OCR
        texto_ocr = extraer_texto_ocr(ruta_archivo)

        # Validar el serial extraído
        resultado = validar_serial(texto_ocr)
        resultado["texto_ocr"] = texto_ocr

        return jsonify(resultado)

    except ValueError as e:
        return jsonify({
            "error": True,
            "mensaje": f"Error procesando imagen: {str(e)}",
        }), 400

    except Exception as e:
        return jsonify({
            "error": True,
            "mensaje": f"Error interno: {str(e)}",
        }), 500

    finally:
        # Eliminar archivo temporal
        if os.path.exists(ruta_archivo):
            os.remove(ruta_archivo)


# ─── Error handlers ─────────────────────────────────────────────────────────
@app.errorhandler(413)
def archivo_muy_grande(e):
    """Maneja archivos que exceden el límite de 5 MB."""
    return jsonify({
        "error": True,
        "mensaje": "El archivo excede el límite de 5 MB.",
    }), 413


@app.errorhandler(404)
def no_encontrado(e):
    """Maneja rutas no encontradas."""
    return jsonify({
        "error": True,
        "mensaje": "Recurso no encontrado.",
    }), 404


# ─── Ejecución local ────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
