# Ejercicio 2. Simulación de autómatas de pila en el software interactivo

El simulador de las prácticas anteriores tiene ahora una pestaña nueva, **Autómatas de pila**, con dos secciones: *Definición y dibujo* y *Simulación*. Reutiliza el lienzo de la Práctica 5 para el dibujo y recorre el cómputo cadena por cadena, transición por transición. Como en las prácticas anteriores, **el cálculo está separado de la pantalla**: los módulos que simulan no importan Flet y se prueban con pytest sin abrir ninguna ventana.

## Qué hay y dónde

| Archivo | Qué hace | Depende de Flet |
|---|---|---|
| [src/pila.py](../../src/pila.py) | El autómata de pila (Q, Σ, Γ, δ, q₀, Z₀, F): operaciones sobre la pila, transiciones λ, no determinismo, criterios de aceptación, árbol de cómputo, texto de los recorridos y las construcciones pila vacía ↔ estado final | No |
| [src/formatos_pila.py](../../src/formatos_pila.py) | Lectura y escritura de autómatas de pila en `.jff` (JFLAP, `<type>pda</type>`) y `.json` | No |
| [src/lienzo.py](../../src/lienzo.py) | El dibujo del lienzo de la Práctica 5, ahora también para autómatas de pila (etiquetas `lee, retira / apila` de varias líneas), y `SimulacionPila`: camino, paso, pila, tope, configuraciones del paso y lo que se resalta | No |
| [src/lienzo_flet.py](../../src/lienzo_flet.py) | Pinta la escena en un `flet.canvas.Canvas` y atiende el arrastre (sin cambios desde la Práctica 5) | Sí |
| [src/controlador_pila.py](../../src/controlador_pila.py) | Lógica de la pantalla: alfabetos, transiciones, archivos, ejemplos y los textos de la simulación | No |
| [src/app_pila.py](../../src/app_pila.py) | Arma la pestaña (formularios, botones, pila dibujada como cajas, listas de configuraciones y traza) | Sí |
| [src/lista5_pila.py](../../src/lista5_pila.py) | Los autómatas de la Lista 5 con su definición del lenguaje, para ejemplos y pruebas | No |

## 2.1 Definición y dibujo del autómata

En *Definición y dibujo* se define, sin escribir código:

- el **alfabeto de entrada Σ**, el **alfabeto de pila Γ** y el **símbolo inicial de la pila** (si se escribe uno que no está en Γ, se agrega; al quitar un símbolo se quitan las transiciones que lo usan y se avisa cuántas);
- el **criterio de aceptación**: *por estado final* o *por pila vacía*;
- los **estados**: se renombran escribiendo y pulsando Enter, la bandera marca el inicial, la casilla *Final* marca los finales y el bote de basura quita el estado con sus transiciones;
- las **transiciones** `lee, retira / apila`: se elige el estado de origen y el de destino y se escribe lo que se lee, lo que se retira del tope y lo que se apila; vacío o `λ` es «nada». Cada transición se lista con un botón para quitarla.

El diagrama se dibuja sobre el lienzo de Flet: un círculo por estado, una flecha sin origen para el estado inicial, **doble círculo para los estados finales** (solo con el criterio por estado final; con pila vacía los finales no cuentan y no se dibujan dobles) y una flecha por cada par de estados con **una línea de etiqueta por transición** (`a, Z / XZ`, con `λ` para lo vacío). Los ciclos, las flechas en ambos sentidos y la colocación de las etiquetas son los de la Práctica 5; para las etiquetas de varias líneas se separan más los estados y la etiqueta se aparta de la flecha lo que mide su caja. Los estados se arrastran con el ratón o con el dedo y la posición se guarda en el autómata y en el `.jff`.

![Definición: Σ, Γ, símbolo inicial, criterio, estados y transiciones del ejemplo del Anexo 1](../../evidencias/practica6/ej2_1_definicion.jpg)

También se pueden **cargar ejemplos** (los ejercicios de la Lista 5 y el Anexo 1 salen en una lista) y **abrir y guardar archivos** `.jff` y `.json` (se guardan en `salidas/`).

![Ejemplos y archivos](../../evidencias/practica6/ej2_7_ejemplos_y_archivos.jpg)

## 2.2 Simulación gráfica

En *Simulación* se escribe una cadena (vacío o `λ` es la cadena vacía) y se pulsa **Validar** (salta al final) o **Paso a paso** (empieza en la configuración inicial). Las flechas llevan **al inicio, al paso anterior, al siguiente y al final**.

En cada paso se ve:

- el **estado** y la **transición resaltados** en el diagrama (el círculo en naranja, la flecha más gruesa y su etiqueta en negrita);
- lo **leído**, la **entrada pendiente**, el **estado** y el **tope**;
- la **pila completa**, dibujada como una columna de cajas con el tope arriba y el fondo abajo, y escrita en texto con el tope a la derecha (como el Anexo 1);
- una frase con la transición usada y su operación (`push(Y)`, `pop(Y)` o `nop`);
- todas las **configuraciones distintas** (estado, entrada pendiente, pila) a las que llega el autómata en ese número de pasos, con una marca (►) en la del camino que se muestra;
- la **traza** completa del camino, una línea por paso.

| Paso 0: configuración inicial | Paso 3: se desapila una Y al leer una b |
|---|---|
| ![Paso 0](../../evidencias/practica6/ej2_2_simulacion_inicio.jpg) | ![Paso 3](../../evidencias/practica6/ej2_3_simulacion_paso_pop.jpg) |

![Paso final: aabb aceptada en el estado final q2 con la pila X](../../evidencias/practica6/ej2_4_simulacion_aceptada.jpg)

### Transiciones λ

Una transición con `λ` en *lee* **no consume entrada**: la entrada pendiente no cambia en ese paso y se resalta como cualquier otra (la última flecha de la captura de arriba, `λ, X / X`). Una transición con `λ` en *retira* no mira ni quita nada del tope; una con `λ` en *apila* no agrega nada.

### Varias transiciones aplicables: no determinismo

Si de una configuración salen varias transiciones aplicables, el autómata sigue **todas**. Las configuraciones se **distinguen por estado, entrada pendiente y pila**: en el paso 1 del ejercicio 346 con `aabbcc` hay dos (la rama `i = j` en q1 y la rama `j = k` en q4), y la lista «Configuraciones de este paso» las muestra juntas. Cada **camino** del cómputo (de la configuración inicial a una configuración que acepta o que ya no tiene sucesoras) se puede recorrer con las flechas ↑ y ↓ junto a «Camino i de N»: primero los que aceptan (el más corto primero) y después los que más entrada consumieron.

![Ejercicio 346: λ-transición y dos configuraciones en el paso 1](../../evidencias/practica6/ej2_5_no_determinismo_y_lambda.jpg)

### Aceptación

La cadena se **acepta** si en **al menos un** recorrido se consume toda la cadena y se cumple el criterio del autómata (el estado es final, o la pila quedó vacía). Si ningún recorrido lo logra, se **rechaza**, y el mensaje dice por qué termina el camino que se muestra (se bloqueó con entrada sin leer, o consumió todo pero el estado no es final / la pila no quedó vacía) y cuántos caminos hay. Si un camino no acepta pero otro sí, el mensaje lo aclara.

![Ejercicio 346: aaabbc se rechaza; ninguno de los 10 caminos acepta](../../evidencias/practica6/ej2_6_simulacion_rechazada.jpg)

## Decisiones de diseño

- **Exploración en anchura.** `AutomataPila.ejecutar` explora por generaciones (la generación k son las configuraciones a las que se llega en k transiciones) y no repite configuraciones iguales. Así una transición λ que no cambia la pila no puede causar un ciclo infinito y cada configuración se expande una vez.
- **Límites.** Una transición λ que apila sin parar daría infinitas configuraciones, así que la altura de la pila se limita a 400 símbolos (`LIMITE_PILA`) y la exploración a 20,000 configuraciones (`LIMITE_CONFIGURACIONES`). Si se alcanza alguno, `Computo.truncado` queda activo y el veredicto de rechazo lo dice (*«el resultado puede estar incompleto»*): no se afirma que una cadena se rechaza cuando solo se agotó el límite. Con las cadenas de los ejercicios nunca se alcanzan.
- **Costo.** El cómputo cuesta lo que cuestan las configuraciones distintas que se alcanzan (cada una se expande una vez). En un autómata determinista cada configuración tiene a lo más una sucesora, así que son pocas (a lo más una por paso); con no determinismo puede haber muchas por generación y el límite acota el peor caso.
- **Los caminos salen del árbol de cómputo.** El simulador gráfico (`SimulacionPila`) no vuelve a calcular nada: toma de `ejecutar` el camino, la lista de generaciones y el veredicto, y solo lleva el índice del camino y el del paso. Avanzar y retroceder no repite el cálculo.
- **Pila con el tope a la derecha** en pantalla y en las tablas (Anexo 1); en las transiciones, la primera letra de *retira* y de *apila* es la del tope, como en JFLAP.

## 2.3 Pruebas automatizadas

Se ejecutan con `pytest -q` (ver el README) y en GitHub Actions con Python 3.11, 3.12 y 3.13.

| Archivo | Pruebas | Qué comprueban |
|---|---|---|
| [tests/test_pila.py](../../tests/test_pila.py) | 67 | **Operaciones de pila** (apilar, desapilar, sin cambio, retirar varios símbolos, error al retirar lo que no está en el tope), **transiciones λ** (no consumen entrada, ciclos λ, λ que apila sin parar), no determinismo, aceptación y rechazo con los dos criterios, aceptación en al menos un recorrido, límites, la **tabla del Anexo 1** (aabb y aaaaaaabbbbbbb) y las construcciones pila vacía ↔ estado final |
| [tests/test_lista5_pila.py](../../tests/test_lista5_pila.py) | 109 | Cada autómata de la Lista 5 acepta **exactamente** su lenguaje (contra un predicado, en todas las cadenas hasta una longitud), las cadenas de cada ejercicio, las descripciones instantáneas de los ejercicios 352 a 356, que los archivos `pilas/*.jff` y `.json` son los del código y la **comparación con JFLAP** |
| [tests/test_formatos_pila.py](../../tests/test_formatos_pila.py) | 62 | Escritura y lectura de `.jff` y `.json`, archivos de JFLAP sin comentario, errores (XML con DOCTYPE, tipo equivocado, estados repetidos, JSON mal formado) |
| [tests/test_lienzo_pila.py](../../tests/test_lienzo_pila.py) | 82 | Cada transición aparece en la etiqueta de su flecha, estado inicial y finales distinguidos, etiquetas que no tapan estados ni otras etiquetas, navegación de `SimulacionPila` (paso, tope, pila, entrada pendiente, λ, caminos), lo resaltado en cada paso y que la simulación llega al mismo veredicto que el autómata |
| [tests/test_app_pila.py](../../tests/test_app_pila.py) | 42 | La pestaña con una página simulada: definir un autómata desde cero, validar y recorrer cadenas, errores, ejemplos y archivos; el punto de entrada y `pyproject.toml` para empaquetar |

### Comparación con JFLAP

`herramientas/jflap_practica6.js` ejecuta **las clases de JFLAP 7.1** (el simulador `PDAStepByStateSimulator` de *Input → Step by State*) con cada `.jff` de [`pilas/`](../../pilas/) y escribe [`evidencias/practica6/jflap_salida.txt`](../../evidencias/practica6/jflap_salida.txt): el veredicto de cada cadena y, para las cadenas de `pilas/trazas.txt`, **las configuraciones a las que llega JFLAP en cada paso**. Las pruebas de pytest leen ese archivo y exigen que el simulador dé **el mismo veredicto en las 2,018 cadenas** y **las mismas configuraciones en cada paso** (incluidas las de los caminos que no aceptan). Así las pruebas siguen comparando con JFLAP aunque se corran en un entorno sin Java.

## Cómo se usa

1. `docker compose up py312` (desde `entorno/`) y abrir <http://localhost:8550>, o `python src/app.py` con Flet instalado.
2. Pestaña **Autómatas de pila**. Arranca con el ejemplo del Anexo 1 (`{aⁿbⁿ : n ≥ 1}`, con X como fondo de la pila).
3. En *Simulación*, escribir `aabb` y pulsar **Paso a paso**; con las flechas se recorre la tabla del Anexo 1.
4. Para otro autómata: *Definición y dibujo* → *Ejemplos* (por ejemplo el 346, que es no determinista) o definir uno nuevo.

## Qué no se probó

- Las capturas se tomaron en el navegador integrado de la herramienta con Flet 0.86.5 en Windows; la interfaz no tiene pruebas automatizadas de pantalla (solo páginas simuladas) ni se probó en Docker.
- El arrastre con el ratón se probó a mano en las capturas del dibujo (Práctica 5) y con eventos simulados en pytest; las etiquetas de varias líneas se revisaron con las pruebas de geometría y a ojo en las capturas.
- La aplicación Android no se compiló ni se probó en un dispositivo: ver [04-android.md](04-android.md).
