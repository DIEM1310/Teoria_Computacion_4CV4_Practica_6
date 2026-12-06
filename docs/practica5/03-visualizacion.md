# Ejercicio 3. Visualización de autómatas en el software interactivo

El simulador ya no muestra el autómata como una imagen: lo **dibuja sobre el lienzo de Flet** (`flet.canvas`), permite **arrastrar los estados** y **recorre una cadena paso a paso** resaltando lo que ocurre. El cálculo está separado del dibujo para poder probarlo con pytest sin abrir ninguna ventana.

## Qué hay y dónde

| Archivo | Qué hace | Depende de Flet |
|---|---|---|
| [src/lienzo.py](../../src/lienzo.py) | Posición inicial de los estados, geometría de estados, flechas, ciclos y etiquetas, arrastre y simulación gráfica (`SimulacionGrafica`) | No |
| [src/lienzo_flet.py](../../src/lienzo_flet.py) | Pinta la escena en un `flet.canvas.Canvas` y atiende el arrastre (`GestureDetector`) | Sí |
| [src/app.py](../../src/app.py) | Usa `LienzoAutomata` en las pestañas *Definición*, *Simulación*, *Conversiones*, *Expresión → autómata* y *Validadores* | Sí |
| [tests/test_lienzo.py](../../tests/test_lienzo.py) | 38 funciones de prueba (214 casos con los parámetros): posiciones, geometría, arrastre, simulación, resultados de las Prácticas 3 y 4 y la capa de Flet con eventos simulados | No abre ventanas |

Como pide el enunciado, **no se usa ninguna biblioteca que dibuje autómatas ni herramientas externas de generación de diagramas**: cada círculo, trazo, punta de flecha y etiqueta es una forma de `flet.canvas` (`Circle`, `Path` con `MoveTo`/`LineTo`/`QuadraticTo`/`CubicTo`/`Close`, y `Text`) cuyas coordenadas calcula `lienzo.py`. El diagrama SVG de la Práctica 3 (`dibujo.py`) se conserva solo para exportar el diagrama a un archivo (*Archivos → Guardar diagrama*), y usa las mismas posiciones que el lienzo.

## 3.1 Dibujo del autómata

### Qué se representa

El dibujo sirve para cualquier autómata importado o definido en el software (AFD, AFN o AFN-λ):

- **Estados**: un círculo por estado, con su nombre (el radio crece con la longitud del nombre).
- **Estado inicial**: una flecha sin origen que llega al círculo desde la izquierda.
- **Estados de aceptación**: un segundo círculo interior (doble círculo).
- **Transiciones**: una flecha con punta por cada par (origen, destino); las etiquetas de varios símbolos entre los mismos dos estados se unen con comas (`0,1`) y la transición λ se escribe `λ`.
- **Ciclos** sobre un mismo estado: una curva cúbica que sale y vuelve al mismo círculo. El ciclo no sale siempre hacia arriba: `_angulo_de_ciclo` prueba ocho direcciones y elige la que más se aparta de las flechas que llegan o salen de ese estado (basta con 90°) y, entre las que se apartan igual, la más despejada de las demás flechas y estados.
- **Transiciones en ambos sentidos** entre dos estados: las dos flechas se curvan hacia lados opuestos (la curvatura se mide a la izquierda del sentido de cada flecha, así que a una misma curvatura positiva se separan solas), de modo que no se encima una con otra.
- **Una flecha que atravesaría otro estado** se curva hasta librarlo (`_curvaturas` revisa 16 puntos de la curva contra los círculos de los demás estados).
- **Etiquetas sin encimar**: cada etiqueta se coloca en el primer sitio, de una lista que va de lo preferido (14 px a la izquierda de la flecha) a lo menos preferido, donde su caja no toque ninguna otra flecha, ningún estado ni otra etiqueta (`_poner_etiquetas`).

### Posición inicial con un procedimiento propio

`disposicion_inicial` (en `lienzo.py`) no usa ninguna biblioteca de acomodo de grafos:

1. **Capas.** La capa de un estado es su distancia (en transiciones de cualquier tipo, también λ) al estado inicial, por búsqueda en anchura. Los estados que no se alcanzan van juntos en una capa final.
2. **Orden dentro de cada capa.** Por el promedio de la fila de sus predecesores en la capa anterior, para que las flechas se crucen poco; a igualdad, por el orden en que se declararon.
3. **Capas anchas.** Una capa de más de 6 estados se parte en varias columnas.
4. **Centrado.** Cada columna se centra verticalmente respecto de la más alta.

Cada estado ocupa su propia pareja (columna, fila), así que **dos estados nunca reciben la misma posición**. Si un archivo trae coordenadas (los `.jff` de JFLAP las traen) se respetan, y a los estados que no las tengan, por ejemplo uno recién agregado, se les da su lugar de la disposición inicial sin mover a los demás. Si dos estados traen las mismas coordenadas, `desencimar` los separa.

### Reubicar los estados arrastrándolos

`LienzoAutomata` envuelve el lienzo en un `GestureDetector` con `on_pan_start`, `on_pan_update` y `on_pan_end`:

1. Al empezar a arrastrar, `estado_en` busca el círculo que contiene el punto del ratón y se guarda el desfase con que se tomó (para que el estado no «salte» al centro del cursor).
2. Mientras se arrastra, `mover_estado` coloca el estado donde el ratón lo lleva, lo mantiene dentro del lienzo (deja sitio a la flecha de entrada y a los ciclos) y, si cae encima de otro, **aparta al otro**; así las posiciones siguen siendo distintas y los círculos no se tocan. Las flechas, los ciclos y las etiquetas se recalculan en cada movimiento.
3. Al soltar, las posiciones se guardan en el autómata (`automata.posiciones`): sobreviven a avanzar y retroceder en la simulación (cada paso crea un lienzo nuevo, que las lee de ahí) y se escriben en las coordenadas del `.jff` al guardarlo.

![Estado C arrastrado a otro lugar: las flechas y el ciclo se recalculan](../../evidencias/practica5/ej3_3_estado_arrastrado.jpg)

### Aplicado a los resultados de las Prácticas 3 y 4

Todas las pestañas que muestran un autómata usan ahora el lienzo, así que se pueden ver el autómata original y el obtenido por cada conversión:

- *Conversiones* (Práctica 3: quitar λ, convertir a AFD, AFD completo, minimizar, quitar inaccesibles): el **autómata original a la izquierda y el resultado a la derecha**, los dos dibujados en el lienzo y los dos reubicables.
- *Expresión → autómata* (Práctica 4): cada pieza de la construcción de Thompson y el AFN-λ final.
- *Validadores* (Práctica 4): el AFD mínimo de cada validador.
- *Definición* y *Simulación*: el autómata que se está editando o simulando.

![El AFND original y el AFD que resulta de «Convertir a AFD», uno junto al otro](../../evidencias/practica5/ej3_5_conversion_original_y_resultado.jpg)

Las pruebas (sección 3.3) dibujan y simulan cada resultado de conversión y de construcción de Thompson y comprueban que sigue dando el mismo veredicto que el autómata de origen.

## 3.2 Simulación gráfica

En la pestaña *Simulación* se escribe una cadena y se pulsa «Paso a paso» (o «Validar», que salta al final). Los botones (al inicio, anterior, siguiente, al final) avanzan y retroceden **símbolo por símbolo**:

- Se **resalta el estado actual**: el círculo se pinta de amarillo con contorno naranja. En un AFN o AFN-λ se resalta el **conjunto de estados activos** (todos los círculos que están activos a la vez, ya con la λ-clausura).
- Se **resalta la transición utilizada**: las flechas que se tomaron para llegar a ese paso (incluidas las transiciones λ) se dibujan más gruesas, en naranja, y con su etiqueta en negritas.
- Se muestra la **parte de la cadena ya leída** y la que **falta por leer**, y los estados activos: `Leído: 0   Por leer: 11   Estados activos: {B, C}`.
- Al terminar, una franja verde (**ACEPTADA**) o roja (**RECHAZADA**) dice si la cadena se acepta y por qué: si terminó de leerla en un estado de aceptación, si se bloqueó antes o si terminó en un estado que no es de aceptación.
- La traza completa de la derecha marca el paso actual.

`SimulacionGrafica` no recalcula nada por su cuenta: usa `Automata.simular` (el mismo de las Prácticas 2 a 4) y solo lleva el paso que se muestra. En el paso k el autómata ya leyó los primeros k símbolos.

![Paso 0: el estado inicial A activo, todo por leer](../../evidencias/practica5/ej3_1_simulacion_inicio.jpg)

![Paso 1 de la cadena 011 en un AFN: los estados activos son B y C, y las transiciones usadas están resaltadas](../../evidencias/practica5/ej3_2_simulacion_paso_afn.jpg)

![Final de la simulación: la cadena se acepta porque termina en el estado de aceptación D](../../evidencias/practica5/ej3_4_simulacion_final_aceptada.jpg)

## 3.3 Pruebas automatizadas

El cálculo está separado del dibujo (`lienzo.py` no importa Flet), de modo que las pruebas comprueban lo que pide el enunciado sin ninguna ventana:

| Lo que pide el enunciado | Pruebas (en `tests/test_lienzo.py`) |
|---|---|
| **La posición asignada a cada estado es única** | `test_la_disposicion_inicial_da_a_cada_estado_una_posicion_unica` (para cada uno de los 131 autómatas entregados de las Prácticas 2 a 4, también tras aplicar las coordenadas del `.jff`); `test_una_capa_muy_ancha_se_parte_en_columnas_sin_repetir_posiciones`; `test_los_estados_inaccesibles_tambien_reciben_posicion`; `test_dos_estados_con_las_mismas_coordenadas_en_el_archivo_se_separan`; `test_un_estado_nuevo_recibe_posicion_sin_mover_a_los_demas` |
| **La posición sigue siendo única al arrastrar** | `test_arrastrar_un_estado_sobre_otro_deja_las_posiciones_unicas_y_el_arrastrado_donde_se_soltó`; `test_arrastres_al_azar_nunca_repiten_posicion_ni_encima_estados` (300 arrastres al azar sobre 8 estados); `test_un_estado_no_sale_del_lienzo_al_arrastrarlo` |
| **La secuencia de estados que se resalta coincide con el recorrido calculado por el simulador** | `test_lo_que_se_resalta_en_cada_paso_es_el_recorrido_del_simulador`: para 7 autómatas (AFD, AFN y AFN-λ) y todas las cadenas de longitud ≤ 4, en cada paso k los estados que la **escena** pinta como activos son exactamente `Paso.conjunto` del recorrido que calcula `Automata.simular` por separado, y las flechas resaltadas son exactamente las `Paso.tomadas`; y la secuencia completa de activos coincide. `test_avanzar_y_retroceder_recorre_los_mismos_pasos_en_sentido_contrario`; `test_lo_leido_y_lo_que_falta_siempre_suman_la_cadena` |
| **El resultado final coincide con el de las prácticas anteriores** | `test_el_veredicto_final_coincide_con_el_de_las_practicas_anteriores` (todas las cadenas de longitud ≤ 5 contra `Automata.acepta`); `test_cada_conversion_de_la_practica_3_se_dibuja_y_conserva_el_veredicto` (quitar λ, AFD y AFD mínimo contra el AFN-λ original); `test_el_afn_lambda_de_thompson_de_la_practica_4_se_dibuja_y_se_simula_como_la_expresion` (contra `re.fullmatch`); `test_el_automata_de_la_eliminacion_de_estados_de_la_practica_4_se_dibuja_igual_que_el_original` |
| Ciclos, ambos sentidos y etiquetas | `test_un_ciclo_es_una_curva_cubica_sobre_el_mismo_estado`; `test_flechas_en_ambos_sentidos_no_se_encima_y_se_curvan_a_lados_opuestos`; `test_el_ciclo_sale_por_el_lado_donde_no_hay_otras_flechas`; `test_una_flecha_que_atravesaria_otro_estado_se_curva_para_librarlo`; `test_en_los_autómatas_chicos_las_etiquetas_no_se_encima` (los 35 autómatas de 1 a 3 estados) |
| La capa de Flet | `test_arrastrar_con_el_raton_mueve_el_estado_y_deja_la_posicion_en_el_automata` (con eventos simulados); `test_las_posiciones_arrastradas_sobreviven_al_cambiar_de_paso_y_se_guardan_en_el_jff`; `test_el_lienzo_activo_pinta_de_otro_color_los_estados_activos` |

Además se actualizaron las dos pruebas de `tests/test_app.py` que miraban el SVG del recuadro (ahora comprueban las formas del lienzo) y se agregaron 59 en `tests/test_gramaticas.py` para los Ejercicios 1 y 2. En total, 1,402 pruebas (1,129 de las prácticas anteriores y 273 nuevas), todas verdes en la máquina de desarrollo con Python 3.13; las mismas se ejecutan en la integración continua con las tres versiones de Python (3.11, 3.12 y 3.13), cuya salida va en `evidencias/practica5/` (pendiente de correr en Docker, ver `PENDIENTES.md`).

## 3.4 Decisiones y límites

- **Flet y no Tkinter.** Se mantiene Flet, que es lo que usan las Prácticas 3 y 4 y el contenedor Docker; el enunciado admite cualquiera de los dos.
- **Etiquetas en grafos densos.** El acomodo de etiquetas evita los choques cuando hay sitio, pero en grafos muy densos no siempre lo hay. Se midió sobre los 131 autómatas `.jff` entregados (cuántos tienen al menos una etiqueta que toca otra etiqueta o un estado): de **1 a 3 estados, 0 de 35**; de 4 a 6 estados, 19 de 54; con 7 o más estados, 23 de 42, casi todos grafos con decenas de transiciones, como los AFD completos de 22 o 48 estados. En esos casos los estados se pueden arrastrar para separar lo que quede encimado.
- **Una sola posición por estado.** Las posiciones viven en el autómata, no en el lienzo, para que el original y sus conversiones (que se copian con `posiciones`) conserven lo que el usuario acomodó.
- **Desplazamiento en un recuadro.** Un diagrama más grande que el recuadro se recorre con la rueda y las barras de desplazamiento del propio recuadro. Arrastrar con el ratón sobre un círculo mueve ese estado (probado en el navegador); arrastrar sobre el fondo no mueve nada y no se usa para desplazar el recuadro.
- **Qué no se probó.** El arrastre real con el ratón se probó a mano en el navegador (las capturas de arriba) y con eventos simulados en pytest, no con pruebas de interfaz automatizadas.
