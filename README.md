# Práctica 6: autómatas de pila en JFLAP y simulación en el software interactivo

Instituto Politécnico Nacional · Escuela Superior de Cómputo

| Dato | Valor |
|---|---|
| Alumno | Diego Polo Santoscoy |
| Boleta | 2025630828 |
| Grupo | 4CV4 |
| Carrera | Ingeniería en Sistemas Computacionales (plan 2020) |
| Unidad de aprendizaje | Teoría de la Computación |
| Profesor | Gabriel Hurtado Avilés |
| Fecha límite de entrega | la de la publicación de la práctica en Classroom |
| Etiqueta de Git | `practica6` |

## Objetivo

Diseñar y simular autómatas de pila en JFLAP para reconocer lenguajes independientes del contexto y ampliar el software interactivo para visualizar los cambios de estado y de la pila durante el procesamiento de una cadena.

## Índice de la práctica

| Ejercicio | Documento |
|---|---|
| 1. Autómatas de pila en JFLAP: ejercicios 345 a 351 y 355 a 361 de la sección «Autómatas con Pila» de la Lista 5 (diseño, transiciones, pruebas con cadenas que sí y que no pertenecen, procesamiento paso a paso, capturas de JFLAP y archivos `.jff`) | [docs/practica6/01-automatas-de-pila-jflap.md](docs/practica6/01-automatas-de-pila-jflap.md) |
| 1. Descripciones instantáneas (ejercicios 352 a 356) | [docs/practica6/02-descripciones-instantaneas.md](docs/practica6/02-descripciones-instantaneas.md) |
| 2. Simulación de autómatas de pila en el software interactivo: definición y dibujo, simulación gráfica con la pila, transiciones λ, no determinismo y pruebas | [docs/practica6/03-simulador.md](docs/practica6/03-simulador.md) |
| Puntaje adicional: aplicación Android con Flet (preparada; **no compilada ni probada en un dispositivo**) | [docs/practica6/04-android.md](docs/practica6/04-android.md) |
| Bibliografía | [docs/bibliografia.md](docs/bibliografia.md) |

Los archivos de JFLAP de esta práctica están en [pilas/](pilas/) (formato `.jff`, un autómata por ejercicio; el `.json` es el mismo autómata en el formato del simulador) y [gramaticas/ej361a.jff](gramaticas/ej361a.jff) (la gramática del ejercicio 361(a)). Las capturas de JFLAP (cada autómata dibujado por el panel de JFLAP 7.1), las capturas del simulador y las salidas de JFLAP y de pytest están en [evidencias/practica6/](evidencias/practica6/). Los resultados de las clases de JFLAP están en [evidencias/practica6/jflap_salida.txt](evidencias/practica6/jflap_salida.txt).

## Repositorio anterior

El entorno de contenedores, el núcleo de los autómatas finitos, los formatos de archivo, los algoritmos de las prácticas 3, 4 y 5 y la interfaz se continúan aquí sin cambios; lo nuevo es `src/pila.py`, `src/formatos_pila.py`, `src/lista5_pila.py`, `src/controlador_pila.py` y `src/app_pila.py` (la pestaña **Autómatas de pila**), y que `src/lienzo.py` dibuja también autómatas de pila. Repositorio de la Práctica 5: <https://github.com/DIEM1310/Teoria_Computacion_4CV4_Practica_5>

## Cómo levantar el entorno y ejecutar las pruebas

Hace falta **Docker Desktop** encendido. La interfaz usa **Flet 0.86.5** (versión fijada en [requirements.txt](requirements.txt)). Hay tres contenedores, uno por versión de Python (3.11, 3.12 y 3.13). Los comandos se ejecutan desde la carpeta `entorno/`:

| Para... | Comando |
|---|---|
| Construir las tres imágenes | `docker compose build` |
| Ejecutar las pruebas en cada contenedor | `docker compose run --rm py311 pytest -q`, y lo mismo con `py312` y `py313` |
| Abrir el simulador | `docker compose up py312` y abrir http://localhost:8550 en el navegador |
| Apagar y limpiar | `docker compose down` |

Las mismas pruebas se ejecutan en GitHub Actions con las tres versiones de Python en cada confirmación y en cada Pull Request ([.github/workflows/pruebas.yml](.github/workflows/pruebas.yml)). Sin Docker, desde la raíz del repositorio y con las dependencias instaladas: `pytest -q`.

## Uso de las funciones nuevas de la Práctica 6

### Pestaña «Autómatas de pila» (Ejercicio 2)

| Función | Cómo se usa |
|---|---|
| Definir un autómata de pila | *Autómatas de pila* → *Definición y dibujo*: Σ, Γ, símbolo inicial de la pila y criterio de aceptación (por estado final o por pila vacía) → *Aplicar*; estados con su bandera de inicial y casilla *Final*; transiciones con *Desde*, *Lee*, *Retira del tope*, *Hacia* y *Apila* (vacío o `λ` es «nada»; en *Retira* y *Apila* la primera letra es la del tope) |
| Ver el dibujo | El diagrama se pinta sobre el lienzo de la Práctica 5: flecha de entrada en el estado inicial, doble círculo en los finales y una línea `lee, retira / apila` por transición. Los estados se arrastran con el ratón o con el dedo |
| Cargar un ejemplo o un archivo | *Ejemplos*: los ejercicios de la Lista 5 y el Anexo 1; *Archivos .jff y .json*: los de `pilas/` y los guardados; o escribir una ruta. Se guarda en `salidas/` (`.jff` abre en JFLAP) |
| Simular paso a paso | *Simulación* → escribir la cadena → **Paso a paso** y recorrerla con las flechas (al inicio, anterior, siguiente, al final). En cada paso se resaltan el estado y la transición, y se muestran lo leído, la entrada pendiente, el tope, la **pila completa**, todas las configuraciones del paso y la traza |
| Transiciones λ y no determinismo | Una transición λ no consume entrada. Si hay varias aplicables se siguen todas, las configuraciones (estado, entrada pendiente, pila) se muestran por separado y cada **camino** se recorre con ↑ y ↓. La cadena se acepta si **algún** recorrido consume toda la cadena y cumple el criterio |

También se pueden usar sin pantalla, desde Python (con `src/` en la ruta):

```python
import lista5_pila as L
import pila as P

a = L.EJERCICIOS["ej346"].automata()          # {aⁱbʲcᵏ : i = j ó j = k}, no determinista
c = a.ejecutar("aabbcc")
print(c.aceptada, c.veredicto())               # True ('Aceptada', 'se consumió toda la cadena y se llegó al estado final q3')
print(P.tabla_de_camino(c.caminos()[0]))       # Estado | Entrada pendiente | Pila | Operación, como el Anexo 1
print(P.descripciones_instantaneas(c.caminos()[0]))
```

### Autómatas de pila en JFLAP (Ejercicio 1)

Cada `.jff` de [pilas/](pilas/) se abre con *File → Open* en JFLAP 7.1; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir el criterio (*Final State* o *Empty Stack*). Para repetir lo que hizo JFLAP (Java 8 y `JFLAP7.1.jar`; desde la raíz del repositorio):

```powershell
python herramientas/generar_practica6.py
jjs -J-Djava.awt.headless=true -J-Dfile.encoding=UTF-8 -cp RUTA\JFLAP7.1.jar herramientas/jflap_practica6.js > evidencias/practica6/jflap_salida.txt
jjs -J-Dfile.encoding=UTF-8 -cp RUTA\JFLAP7.1.jar herramientas/jflap_capturas_practica6.js
python herramientas/generar_docs6.py
```

## Notación aceptada por el analizador de expresiones

Sin cambios desde la Práctica 4: `+` para la unión, la yuxtaposición para la concatenación, `*` para la cerradura de Kleene, `λ` para la palabra vacía, `∅` para el lenguaje vacío y paréntesis para agrupar.

## Estructura del repositorio

| Carpeta o archivo | Contenido |
|---|---|
| `src/pila.py` | Autómatas de pila: operaciones sobre la pila, transiciones λ, no determinismo, aceptación por estado final y por pila vacía, árbol de cómputo, tablas de recorrido y la conversión entre los dos criterios; no depende de Flet |
| `src/formatos_pila.py` | Lectura y escritura de autómatas de pila en `.jff` (`<type>pda</type>`) y `.json` |
| `src/lista5_pila.py` | Los autómatas de los ejercicios 345 a 361 de la Lista 5, cada uno con la definición de su lenguaje y cadenas de prueba |
| `src/lienzo.py`, `src/lienzo_flet.py` | El dibujo de la Práctica 5 (ahora también de autómatas de pila) y `SimulacionPila`, la simulación gráfica; `lienzo.py` no depende de Flet |
| `src/controlador_pila.py`, `src/app_pila.py` | Lógica y pantalla de la pestaña *Autómatas de pila* |
| `src/app.py`, `src/controlador.py`, `src/dibujo.py`, `src/main.py` | Interfaz principal con Flet, su lógica, la exportación a SVG y el punto de entrada para `flet build` |
| `src/gramaticas.py`, `src/lista5.py` | Gramáticas y formas normales (Práctica 5; aquí se usan para comprobar la gramática del ejercicio 361(a)) |
| `src/automata.py`, `src/expresiones.py`, `src/validadores.py`, `src/formatos.py`, `src/lenguajes.py`, `src/ejercicios.py`, `src/construcciones.py` | Núcleo de las prácticas anteriores, sin cambios |
| `tests/test_pila.py`, `tests/test_lista5_pila.py`, `tests/test_formatos_pila.py`, `tests/test_lienzo_pila.py`, `tests/test_app_pila.py` | Pruebas de esta práctica (362): pila, transiciones λ, aceptación y rechazo, los ejercicios de la Lista 5, la comparación con JFLAP, los formatos, el dibujo, la simulación gráfica y la pantalla |
| `tests/` | El resto de las pruebas con pytest (Prácticas 2 a 5, sin cambios salvo el título de la ventana) |
| `pilas/` | Autómatas de pila de la práctica en `.jff` y `.json`, sus cadenas de prueba, el manifiesto y las cadenas que se comparan con JFLAP |
| `automatas/`, `gramaticas/` | Autómatas finitos de las prácticas anteriores y gramáticas (Práctica 5 y la 361(a)) |
| `docs/practica6/` | Documentos de esta práctica, en Markdown |
| `evidencias/practica6/` | Capturas de JFLAP (`jflap/`), capturas del simulador, salida de las clases de JFLAP y salida de pytest |
| `herramientas/generar_practica6.py`, `herramientas/jflap_practica6.js`, `herramientas/jflap_capturas_practica6.js`, `herramientas/generar_docs6.py` | Generan los `.jff`, repiten con JFLAP 7.1 las pruebas, dibujan los autómatas con JFLAP y escriben `docs/practica6/01-` y `02-` |
| `pyproject.toml` | Configuración de `flet build` para el empaquetado en Android |

## Formatos de archivo y convención para λ

Los autómatas finitos conservan lo de la Práctica 3: `.jff`, `.json` y `.xml`, con la cadena vacía como símbolo leído. Los autómatas de pila usan `.jff` de JFLAP con `<read>`, `<pop>` y `<push>` (el vacío es el elemento vacío, `<read/>`) y `.json`; como JFLAP no guarda el alfabeto, el símbolo inicial de la pila ni el criterio de aceptación, este programa agrega al `.jff` un comentario XML que JFLAP ignora (`<!--tc-pila criterio=pila_vacia fondo=Z-->`) y lo recupera al leer. JFLAP siempre empieza con la `Z` en la pila, por eso los `.jff` de la práctica usan `Z`.

## Entrega

La entrega se identifica con la etiqueta de Git `practica6`.
