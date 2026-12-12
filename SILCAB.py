from pathlib import Path

# Punto de entrada independiente: app.py se conserva para BIOMEDICS.
archivo_silcab = Path(__file__).with_name("prototipo_servicios.py")
codigo_silcab = archivo_silcab.read_text(encoding="utf-8")
exec(compile(codigo_silcab, str(archivo_silcab), "exec"))
