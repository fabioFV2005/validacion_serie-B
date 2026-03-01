# Validador de Billetes Bolivianos — Serie B

Sistema web en Flask para validar números de serie de billetes bolivianos.  
Detecta billetes Serie B con rangos prohibidos (sin valor legal).

---

## Estructura del proyecto

```
validacion/
├── app.py                      # Aplicación Flask principal
├── config.py                   # Configuración centralizada
├── wsgi.py                     # Punto de entrada WSGI (PythonAnywhere)
├── requirements.txt            # Dependencias Python
├── validators/
│   ├── __init__.py
│   ├── serial_validator.py     # Lógica de validación de series
│   └── ocr_processor.py       # Procesamiento OCR con pytesseract
├── static/
│   ├── css/style.css           # Estilos (celeste moderno, responsive)
│   └── js/app.js               # Lógica frontend
├── templates/
│   └── index.html              # Interfaz principal
└── uploads/                    # Archivos temporales (se borran automáticamente)
```

---

## Requisitos previos

- Python 3.10+
- Tesseract OCR instalado en el sistema

### Instalar Tesseract (Windows)

1. Descargar desde: https://github.com/UB-Mannheim/tesseract/wiki
2. Instalar y anotar la ruta (ej: `C:\Program Files\Tesseract-OCR\tesseract.exe`)
3. En `config.py`, descomentar y ajustar `TESSERACT_CMD`

### Instalar Tesseract (Linux / PythonAnywhere)

```bash
sudo apt-get install tesseract-ocr
```

---

## Instalación local

```bash
# 1. Crear entorno virtual (si no existe)
py -3.10 -m venv .venv

# 2. Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

---

## Uso

### Interfaz web
1. Abrir `http://localhost:5000` en el navegador.
2. **Modo manual:** Escribir el número de serie (ej: `011025800 B`) y presionar "Validar".
3. **Modo imagen:** Subir una foto del billete (drag & drop o selección). El sistema usa OCR para extraer el serial automáticamente.

### API REST

**Endpoint:** `POST /api/validate`

#### Validación por texto (JSON):
```bash
curl -X POST http://localhost:5000/api/validate \
  -H "Content-Type: application/json" \
  -d '{"serial": "80000000 B"}'
```

#### Validación por imagen (multipart):
```bash
curl -X POST http://localhost:5000/api/validate \
  -F "image=@billete.jpg"
```

#### Respuesta:
```json
{
  "status": "prohibido",
  "mensaje": "Billete Serie B sin valor legal",
  "detalle": "El número 80000000 B se encuentra dentro del rango prohibido 76310012-85139995 de la denominación Bs50.",
  "serie": "80000000 B",
  "denominacion": "Bs50",
  "rango": "76310012-85139995"
}
```

**Posibles valores de `status`:**
| Status | Significado |
|--------|-------------|
| `valido` | Billete válido (Serie B fuera de rangos prohibidos) |
| `prohibido` | Billete Serie B sin valor legal |
| `no_detectado` | No se encontró número de serie válido |
| `no_serie_b` | Serie diferente a B (se considera válido) |

---

## Deploy en PythonAnywhere

### 1. Subir archivos
Subir todo el proyecto a `/home/tu_usuario/validacion/`

### 2. Crear entorno virtual en PythonAnywhere
```bash
cd /home/tu_usuario/validacion
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configurar Web App
1. Ir a la pestaña **Web** en PythonAnywhere.
2. Crear nueva web app → **Manual configuration** → **Python 3.10**.
3. Configurar:

**Source code:**
```
/home/tu_usuario/validacion
```

**Working directory:**
```
/home/tu_usuario/validacion
```

**Virtualenv:**
```
/home/tu_usuario/validacion/.venv
```

### 4. Configurar WSGI
En el archivo WSGI de PythonAnywhere (el que genera automáticamente), reemplazar todo el contenido con:

```python
import sys
import os

project_home = '/home/tu_usuario/validacion'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from app import app as application
```

### 5. Recargar
Presionar **Reload** en la pestaña Web.

---

## Formato del número de serie

- 8 o 9 dígitos numéricos
- Espacio opcional
- Letra final obligatoria
- Regex: `\d{8,9}\s?[A-Z]`
- Para este sistema solo se validan las terminadas en **B**

**Ejemplo válido:** `011025800 B`

---

## Notas

- Los archivos subidos se eliminan automáticamente después del procesamiento.
- Límite de archivo: 5 MB.
- Extensiones permitidas: PNG, JPG, JPEG, BMP, TIFF, WEBP.
- No se usa base de datos.
