"""Punto de entrada del simulador para empaquetarlo con `flet build` (Android, escritorio o web).

`flet build` busca un `main.py` con una función `main(page)` o con una llamada a `ft.run(...)`. La interfaz vive en
`app.py` (que también se puede ejecutar directamente: `python src/app.py`); este archivo solo la expone con el nombre
que espera Flet. La configuración del paquete (nombre, versión, dependencias, carpeta de la aplicación) está en
`pyproject.toml`, en la raíz del repositorio. Ver docs/practica6/04-android.md.
"""

import flet as ft

from app import main

if __name__ == "__main__":
    ft.run(main)
