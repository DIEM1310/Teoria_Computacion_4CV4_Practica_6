# Puntaje adicional: el simulador como aplicación Android con Flet

El enunciado da puntaje adicional por «empaquetar y desplegar el software interactivo como aplicación Android con Flet y demostrar que la simulación funciona en un dispositivo móvil».

> **Estado: preparado, no compilado ni probado en un dispositivo.** En el equipo donde se hizo la práctica no hay Flutter, SDK de Android ni dispositivo, así que **no se generó el APK ni se grabó la demostración**. Lo que sí está hecho es lo que `flet build` necesita; los pasos para compilar y probar están abajo.

## Lo que ya está en el repositorio

| Archivo | Para qué |
|---|---|
| [pyproject.toml](../../pyproject.toml) | Configuración de `flet build`: nombre, versión, dependencias (`flet==0.86.5`, la misma versión que usa el resto del proyecto), `org`, `product` y `[tool.flet.app] path = "src"` |
| [src/main.py](../../src/main.py) | Punto de entrada que Flet busca (`main.py`); solo expone `main(page)` de `app.py` |

La aplicación solo importa Flet y la biblioteca estándar (no usa `uvloop`, `fastapi` ni otros paquetes de `requirements.txt`, que son del servidor web de Docker), por eso `dependencies` lleva únicamente `flet`. Las pruebas `test_el_punto_de_entrada_para_flet_build_expone_la_aplicacion` y `test_pyproject_configura_flet_build_para_la_carpeta_src` (en `tests/test_app_pila.py`) comprueban que ambos archivos existen y son coherentes.

## Cómo compilarla y probarla

Requisitos (los pide `flet build`, que avisa qué falta): Flutter, el SDK de Android con sus *command-line tools* y JDK 17.

```powershell
pip install "flet-cli==0.86.5"
flet build apk            # desde la raíz del repositorio; deja el APK en build/apk/
adb install build/apk/app-release.apk
```

(Para una prueba rápida en un solo procesador: `flet build apk --arch arm64-v8a`.) En el teléfono: abrir la app → pestaña **Autómatas de pila** → *Simulación* → escribir `aabb` → **Paso a paso**. La demostración que pide el enunciado son capturas o un video de esa pantalla en el dispositivo, que deben agregarse a `evidencias/practica6/` y a este documento.

## Qué esperar en el teléfono

- **Debería funcionar sin cambios (no verificado):** el cálculo (`pila.py`, `lienzo.py`) es Python puro, el dibujo usa `flet.canvas` (que Flutter pinta en Android) y el arrastre de estados usa `GestureDetector`, que en un dispositivo táctil atiende el dedo. Falta comprobarlo en el teléfono.
- **Los ejemplos de la Lista 5 y el Anexo 1** están en el código (`lista5_pila.py`), así que el selector *Ejemplos* funciona. La carpeta `pilas/` no viaja en el paquete (solo se empaqueta `src/`), así que la lista *Archivos .jff y .json* aparece vacía, y guardar en `salidas/` puede fallar porque la carpeta de la aplicación es de solo lectura (el mensaje de error se muestra en pantalla).
- **No se revisó** el diseño en una pantalla angosta: las pestañas son muchas (la barra se desplaza) y los formularios usan filas que se envuelven; puede hacer falta ajustar anchos.
