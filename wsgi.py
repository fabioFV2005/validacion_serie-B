"""
Punto de entrada WSGI para PythonAnywhere.

En la configuración de PythonAnywhere, apuntar a este archivo:
  /home/tu_usuario/validacion/wsgi.py
"""
import sys
import os

# Agregar el directorio del proyecto al path
project_home = os.path.dirname(os.path.abspath(__file__))
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from app import app as application  # noqa: E402
