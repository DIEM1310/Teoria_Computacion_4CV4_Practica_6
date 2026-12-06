# Ejercicio 1. Autómatas de pila en JFLAP (sección «Autómatas con Pila» de la Lista 5)

Se diseñaron los autómatas de pila de los ejercicios **345 a 351** y **355 a 361** de la Lista 5 (los ejercicios 352 a 354 piden las descripciones instantáneas y están en [02-descripciones-instantaneas.md](02-descripciones-instantaneas.md)). Cada autómata está guardado en formato `.jff` en [`pilas/`](../../pilas/), se capturó en JFLAP y se probó con cadenas que pertenecen y que no pertenecen al lenguaje.

## Cómo se comprobó cada autómata

1. **Contra la definición del lenguaje.** `src/lista5_pila.py` define cada lenguaje con un predicado de Python que no usa autómatas (por ejemplo, `w == '0'*n + '1'*n`); el autómata y el predicado deben coincidir en **todas** las cadenas de Σ* hasta una longitud (511 a 3,280 cadenas por ejercicio).
2. **Contra JFLAP 7.1.** `herramientas/jflap_practica6.js` carga cada `.jff` con las clases de JFLAP (`file.XMLCodec` y `automata.pda.PDAStepByStateSimulator`), elige el criterio de aceptación del ejercicio y prueba las cadenas: el veredicto de JFLAP coincidió con el esperado en las 2,018 cadenas probadas, y las configuraciones por las que pasa JFLAP en cada paso (para las cadenas de `pilas/trazas.txt`) son **las mismas** que calcula el simulador (`tests/test_lista5_pila.py`).
3. **Con pytest** en las tres versiones de Python (`tests/test_pila.py`, `tests/test_lista5_pila.py`, `tests/test_formatos_pila.py`).

Las imágenes de los autómatas las dibuja el propio panel de JFLAP (`gui.viewer.AutomatonPane`) sobre una imagen: `herramientas/jflap_capturas_practica6.js`.

## Interpretaciones y convenciones

- **Notación de las transiciones.** `lee, retira / apila` como en la Lista 5 y como las captura JFLAP (en JFLAP se ve `lee, retira; apila`). `λ` en *lee* es no consumir entrada; en *retira*, no mirar ni quitar nada de la pila; en *apila*, no agregar nada. En *retira* y *apila* **la primera letra es la del tope**: `a, Z / XZ` quita la Z y vuelve a colocarla debajo de una X, es decir, solo apila una X (el Anexo 1 lo llama `push(X)`).
- **Símbolo inicial de la pila.** Es la `Z` de JFLAP (en la Lista 5, α₀). JFLAP siempre empieza con `Z`, por eso los `.jff` de esta práctica la usan.
- **Pila en las tablas.** Se escribe con el tope **a la derecha**, como en el Anexo 1 del enunciado: `ZXX` tiene la Z en el fondo y dos X encima. La pila vacía se escribe λ.
- **Criterio de aceptación.** Los ejercicios 345 a 351 piden aceptar *por estado de aceptación*; 357, 358, 359 y 361(b), *por pila vacía*; 360 y 361(c), *por estado final*; 355 y 356 dan autómatas que aceptan por pila vacía. La cadena se acepta si **se consume toda** y se cumple el criterio en **al menos un** recorrido.
- **ℕ = {0, 1, 2, …}.** Donde el enunciado dice «n ∈ ℕ» (345, 349, 351) la cadena vacía (o la que tiene n = 0) pertenece al lenguaje.
- **Ejercicio 350.** Se toma L = {ω₁ω₂ : |ω₁| = |ω₂| y ω₁ ≠ ω₂ᴿ} sobre Σ = {0, 1}: las cadenas de longitud par que **no** son palíndromos. Si no se exigiera |ω₁| = |ω₂|, toda cadena no vacía estaría en el lenguaje (basta ω₁ = λ y ω₂ = ω, porque ω ≠ λ), y el ejercicio se reduciría a un autómata de un estado; el enunciado de la Lista 5 no dice el alfabeto ni la condición de longitud, así que esta es la lectura que le da sentido al ejercicio.
- **Ejercicios 355 y 356.** Piden dibujar el diagrama de un autómata con pila de las figuras y las descripciones instantáneas de la palabra indicada. Se dibuja P tal cual está en la figura y, además, el autómata R equivalente que acepta **por estado final** (construcción estándar, `pila.pila_vacia_a_estado_final`): un estado inicial nuevo coloca un fondo nuevo (la Z de JFLAP) debajo del símbolo inicial de P; cuando P vacía su pila solo queda el fondo nuevo y R pasa a un estado final nuevo. Se comprobó que L(R) = N(P) con todas las cadenas de {0, 1}* de longitud ≤ 10 y con JFLAP.

## Resumen

| Ej. | Lenguaje | Criterio | Estados | Transiciones | Determinista | Archivo | Cadenas en JFLAP |
|---|---|---|---|---|---|---|---|
| 345 | L = {0ⁿ1ⁿ : n ≥ 0} | por estado final | 3 | 6 | no | [`Ej_345_0n1n.jff`](../../pilas/Ej_345_0n1n.jff) | 65 |
| 346 | L = {aⁱbʲcᵏ : i = j ó j = k} | por estado final | 8 | 15 | no | [`Ej_346_i_igual_j_o_j_igual_k.jff`](../../pilas/Ej_346_i_igual_j_o_j_igual_k.jff) | 368 |
| 347 | L = {w ∈ {0,1}* : #₀(w) = 2·#₁(w)} | por estado final | 3 | 10 | no | [`Ej_347_doble_de_ceros_que_de_unos.jff`](../../pilas/Ej_347_doble_de_ceros_que_de_unos.jff) | 68 |
| 348 | L = {w ∈ {0,1}* : todo prefijo tiene #₀ ≥ #₁} | por estado final | 1 | 3 | sí | [`Ej_348_prefijos_con_mas_ceros.jff`](../../pilas/Ej_348_prefijos_con_mas_ceros.jff) | 66 |
| 349 | L = {aⁿbᵐcⁿ⁺ᵐ : n, m ≥ 0} | por estado final | 4 | 10 | no | [`Ej_349_an_bm_cnm.jff`](../../pilas/Ej_349_an_bm_cnm.jff) | 369 |
| 350 | L = {ω₁ω₂ : \|ω₁\| = \|ω₂\| y ω₁ ≠ ω₂ᴿ}, Σ = {0, 1} | por estado final | 4 | 16 | no | [`Ej_350_w1_distinto_de_w2_inverso.jff`](../../pilas/Ej_350_w1_distinto_de_w2_inverso.jff) | 68 |
| 351 | L = {ab(ab)ⁿb(ba)ⁿ : n ≥ 0} | por estado final | 7 | 8 | sí | [`Ej_351_ab_abn_b_ban.jff`](../../pilas/Ej_351_ab_abn_b_ban.jff) | 68 |
| 355 | N(P): el lenguaje que P acepta por pila vacía | por pila vacía | 1 | 6 | sí | [`Ej_355_figura_1.jff`](../../pilas/Ej_355_figura_1.jff) | 63 |
| 356 | N(P): el lenguaje que P acepta por pila vacía | por pila vacía | 2 | 11 | no | [`Ej_356_figura_2.jff`](../../pilas/Ej_356_figura_2.jff) | 63 |
| 357 | L = {aⁿbᵐaⁿ : m, n ≥ 1} | por pila vacía | 4 | 7 | sí | [`Ej_357_an_bm_an_pila_vacia.jff`](../../pilas/Ej_357_an_bm_an_pila_vacia.jff) | 66 |
| 358 | L = {aⁿb²ⁿ : n ≥ 1} | por pila vacía | 3 | 5 | sí | [`Ej_358_an_b2n_pila_vacia.jff`](../../pilas/Ej_358_an_b2n_pila_vacia.jff) | 66 |
| 359 | L = {aᵐbᵐcⁿ : m, n ≥ 1} | por pila vacía | 4 | 7 | no | [`Ej_359_am_bm_cn_pila_vacia.jff`](../../pilas/Ej_359_am_bm_cn_pila_vacia.jff) | 366 |
| 360 | L = {aⁿbᵐaⁿ : m, n ≥ 1} | por estado final | 4 | 7 | sí | [`Ej_360_an_bm_an_estado_final.jff`](../../pilas/Ej_360_an_bm_an_estado_final.jff) | 66 |
| 361b | L = {aᵐbⁿ : n < m} | por pila vacía | 3 | 8 | no | [`Ej_361b_am_bn_n_menor_que_m_pila_vacia.jff`](../../pilas/Ej_361b_am_bn_n_menor_que_m_pila_vacia.jff) | 65 |
| 361c | L = {aᵐbⁿ : n < m} | por estado final | 3 | 6 | no | [`Ej_361c_am_bn_n_menor_que_m_estado_final.jff`](../../pilas/Ej_361c_am_bn_n_menor_que_m_estado_final.jff) | 65 |

## Ejercicios

### Ejercicio 345 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para L = {0ⁿ1ⁿ : n ∈ ℕ}.

**Lenguaje.** L = {0ⁿ1ⁿ : n ≥ 0}.

*Nota.* Se toma ℕ = {0, 1, 2, …}, así que λ pertenece al lenguaje.

#### Diseño

Cada 0 apila una X; al llegar el primer 1 se pasa a q1, donde cada 1 desapila una X. La λ-transición a qf solo se puede tomar cuando en el tope queda la Z, es decir, cuando hay tantos 1 como 0. Con n = 0 (la cadena vacía) la transición λ sale directamente de q0.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, qf |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | qf |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | 0 | Z | q0 | XZ | push(X) |
| q0 | 0 | X | q0 | XX | push(X) |
| q0 | 1 | X | q1 | λ | pop(X) |
| q1 | 1 | X | q1 | λ | pop(X) |
| q0 | λ | Z | qf | Z | nop |
| q1 | λ | Z | qf | Z | nop |

#### Captura de JFLAP

![Ej_345_0n1n dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_345_0n1n.png)

Archivo para JFLAP: [`pilas/Ej_345_0n1n.jff`](../../pilas/Ej_345_0n1n.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| λ | pertenece | acepta | acepta |
| 01 | pertenece | acepta | acepta |
| 0011 | pertenece | acepta | acepta |
| 000111 | pertenece | acepta | acepta |
| 00001111 | pertenece | acepta | acepta |
| 0 | no pertenece | rechaza | rechaza |
| 1 | no pertenece | rechaza | rechaza |
| 10 | no pertenece | rechaza | rechaza |
| 001 | no pertenece | rechaza | rechaza |
| 011 | no pertenece | rechaza | rechaza |
| 0101 | no pertenece | rechaza | rechaza |
| 00111 | no pertenece | rechaza | rechaza |
| 0110 | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`0011` → ACEPTADA.** Camino que acepta (de 2 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      0011               Z     configuración inicial
q0      011                ZX    push(X) al leer 0
q0      11                 ZXX   push(X) al leer 0
q1      1                  ZX    pop(X) al leer 1
q1      λ                  Z     pop(X) al leer 1
qf      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final qf.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,0011,Z)
- paso 1: (q0,011,ZX)  (qf,0011,Z)
- paso 2: (q0,11,ZXX)
- paso 3: (q1,1,ZX)
- paso 4: (q1,λ,Z)
- paso 5: (qf,λ,Z)

</details>

**`001` → RECHAZADA.** Ninguno de los 2 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila  Operación
q0      001                Z     configuración inicial
q0      01                 ZX    push(X) al leer 0
q0      1                  ZXX   push(X) al leer 0
q1      λ                  ZX    pop(X) al leer 1
```

Resultado: este recorrido consume toda la cadena pero q1 no es final; ninguna de las 5 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,001,Z)
- paso 1: (q0,01,ZX)  (qf,001,Z)
- paso 2: (q0,1,ZXX)
- paso 3: (q1,λ,ZX)

</details>


### Ejercicio 346 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para L = {aⁱbʲcᵏ : i = j ó j = k}.

**Lenguaje.** L = {aⁱbʲcᵏ : i = j ó j = k}.

*Nota.* Es no determinista: la primera transición λ elige qué igualdad se va a comprobar.

#### Diseño

Es no determinista: antes de leer nada, una λ-transición elige qué igualdad se va a comprobar. Rama de arriba (i = j): q1 apila una X por cada a, q2 la desapila con cada b y, cuando queda la Z, q3 deja pasar cualquier número de c. Rama de abajo (j = k): q4 deja pasar las a sin tocar la pila, q5 apila una X por cada b y q6 la desapila con cada c. La cadena se acepta si alguna de las dos ramas la consume toda y llega a su estado final (q3 o q7).

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, q3, q4, q5, q6, q7 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | q3, q7 |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | λ | Z | q1 | Z | nop |
| q0 | λ | Z | q4 | Z | nop |
| q1 | a | Z | q1 | XZ | push(X) |
| q1 | a | X | q1 | XX | push(X) |
| q1 | λ | λ | q2 | λ | nop |
| q2 | b | X | q2 | λ | pop(X) |
| q2 | λ | Z | q3 | Z | nop |
| q3 | c | Z | q3 | Z | nop |
| q4 | a | λ | q4 | λ | nop |
| q4 | λ | λ | q5 | λ | nop |
| q5 | b | Z | q5 | XZ | push(X) |
| q5 | b | X | q5 | XX | push(X) |
| q5 | λ | λ | q6 | λ | nop |
| q6 | c | X | q6 | λ | pop(X) |
| q6 | λ | Z | q7 | Z | nop |

#### Captura de JFLAP

![Ej_346_i_igual_j_o_j_igual_k dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_346_i_igual_j_o_j_igual_k.png)

Archivo para JFLAP: [`pilas/Ej_346_i_igual_j_o_j_igual_k.jff`](../../pilas/Ej_346_i_igual_j_o_j_igual_k.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 3,280 cadenas de Σ* de longitud ≤ 7: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| λ | pertenece | acepta | acepta |
| a | pertenece | acepta | acepta |
| abc | pertenece | acepta | acepta |
| aabbcc | pertenece | acepta | acepta |
| aabb | pertenece | acepta | acepta |
| bbcc | pertenece | acepta | acepta |
| abcc | pertenece | acepta | acepta |
| aabbc | pertenece | acepta | acepta |
| c | pertenece | acepta | acepta |
| bc | pertenece | acepta | acepta |
| abb | no pertenece | rechaza | rechaza |
| aaabbc | no pertenece | rechaza | rechaza |
| aabcc | no pertenece | rechaza | rechaza |
| ba | no pertenece | rechaza | rechaza |
| cb | no pertenece | rechaza | rechaza |
| aabbbc | no pertenece | rechaza | rechaza |
| abcab | no pertenece | rechaza | rechaza |
| aaabcc | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`aabb` → ACEPTADA.** Camino que acepta (de 8 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      aabb               Z     configuración inicial
q1      aabb               Z     nop (transición λ)
q1      abb                ZX    push(X) al leer a
q1      bb                 ZXX   push(X) al leer a
q2      bb                 ZXX   nop (transición λ)
q2      b                  ZX    pop(X) al leer b
q2      λ                  Z     pop(X) al leer b
q3      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final q3.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabb,Z)
- paso 1: (q1,aabb,Z)  (q4,aabb,Z)
- paso 2: (q1,abb,ZX)  (q2,aabb,Z)  (q4,abb,Z)  (q5,aabb,Z)
- paso 3: (q1,bb,ZXX)  (q2,abb,ZX)  (q3,aabb,Z)  (q4,bb,Z)  (q5,abb,Z)  (q6,aabb,Z)
- paso 4: (q2,bb,ZXX)  (q5,bb,Z)  (q6,abb,Z)  (q7,aabb,Z)
- paso 5: (q2,b,ZX)  (q5,b,ZX)  (q6,bb,Z)  (q7,abb,Z)
- paso 6: (q2,λ,Z)  (q5,λ,ZXX)  (q6,b,ZX)  (q7,bb,Z)
- paso 7: (q3,λ,Z)  (q6,λ,ZXX)

</details>

**`abb` → RECHAZADA.** Ninguno de los 6 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abb                Z     configuración inicial
q4      abb                Z     nop (transición λ)
q4      bb                 Z     nop al leer a
q5      bb                 Z     nop (transición λ)
q5      b                  ZX    push(X) al leer b
q5      λ                  ZXX   push(X) al leer b
q6      λ                  ZXX   nop (transición λ)
```

Resultado: este recorrido consume toda la cadena pero q6 no es final; ninguna de las 20 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abb,Z)
- paso 1: (q1,abb,Z)  (q4,abb,Z)
- paso 2: (q1,bb,ZX)  (q2,abb,Z)  (q4,bb,Z)  (q5,abb,Z)
- paso 3: (q2,bb,ZX)  (q3,abb,Z)  (q5,bb,Z)  (q6,abb,Z)
- paso 4: (q2,b,Z)  (q5,b,ZX)  (q6,bb,Z)  (q7,abb,Z)
- paso 5: (q3,b,Z)  (q5,λ,ZXX)  (q6,b,ZX)  (q7,bb,Z)
- paso 6: (q6,λ,ZXX)

</details>


### Ejercicio 347 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para el conjunto de las cadenas con el doble de ceros que de unos.

**Lenguaje.** L = {w ∈ {0,1}* : #₀(w) = 2·#₁(w)}.

*Nota.* La pila guarda la diferencia #₀ − 2·#₁: A por cada cero de más y B por cada par de ceros que falta.

#### Diseño

La pila guarda v = #₀ − 2·#₁ como v símbolos A (sobran ceros) o −v símbolos B (faltan ceros). Un 0 suma 1: desapila una B si la hay y, si no, apila una A. Un 1 resta 2: se resta una unidad al leerlo (q0 → q1) y la otra con una transición λ de q1 a q0, que desapila una A o apila una B. Cuando solo queda la Z (v = 0) una λ-transición lleva a qf.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, qf |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, A, B} |
| Símbolo inicial de la pila | Z |
| Estados finales F | qf |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | 0 | Z | q0 | AZ | push(A) |
| q0 | 0 | A | q0 | AA | push(A) |
| q0 | 0 | B | q0 | λ | pop(B) |
| q0 | 1 | Z | q1 | BZ | push(B) |
| q0 | 1 | A | q1 | λ | pop(A) |
| q0 | 1 | B | q1 | BB | push(B) |
| q1 | λ | Z | q0 | BZ | push(B) |
| q1 | λ | A | q0 | λ | pop(A) |
| q1 | λ | B | q0 | BB | push(B) |
| q0 | λ | Z | qf | Z | nop |

#### Captura de JFLAP

![Ej_347_doble_de_ceros_que_de_unos dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_347_doble_de_ceros_que_de_unos.png)

Archivo para JFLAP: [`pilas/Ej_347_doble_de_ceros_que_de_unos.jff`](../../pilas/Ej_347_doble_de_ceros_que_de_unos.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| λ | pertenece | acepta | acepta |
| 001 | pertenece | acepta | acepta |
| 010 | pertenece | acepta | acepta |
| 100 | pertenece | acepta | acepta |
| 000011 | pertenece | acepta | acepta |
| 011000 | pertenece | acepta | acepta |
| 001001 | pertenece | acepta | acepta |
| 100100 | pertenece | acepta | acepta |
| 0 | no pertenece | rechaza | rechaza |
| 1 | no pertenece | rechaza | rechaza |
| 00 | no pertenece | rechaza | rechaza |
| 01 | no pertenece | rechaza | rechaza |
| 11 | no pertenece | rechaza | rechaza |
| 0011 | no pertenece | rechaza | rechaza |
| 0001 | no pertenece | rechaza | rechaza |
| 000111 | no pertenece | rechaza | rechaza |
| 1100 | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`010` → ACEPTADA.** Camino que acepta (de 2 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      010                Z     configuración inicial
q0      10                 ZA    push(A) al leer 0
q1      0                  Z     pop(A) al leer 1
q0      0                  ZB    push(B) (transición λ)
q0      λ                  Z     pop(B) al leer 0
qf      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final qf.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,010,Z)
- paso 1: (q0,10,ZA)  (qf,010,Z)
- paso 2: (q1,0,Z)
- paso 3: (q0,0,ZB)
- paso 4: (q0,λ,Z)
- paso 5: (qf,λ,Z)

</details>

**`0011` → RECHAZADA.** Ninguno de los 3 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila  Operación
q0      0011               Z     configuración inicial
q0      011                ZA    push(A) al leer 0
q0      11                 ZAA   push(A) al leer 0
q1      1                  ZA    pop(A) al leer 1
q0      1                  Z     pop(A) (transición λ)
q1      λ                  ZB    push(B) al leer 1
q0      λ                  ZBB   push(B) (transición λ)
```

Resultado: este recorrido consume toda la cadena pero q0 no es final; ninguna de las 9 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,0011,Z)
- paso 1: (q0,011,ZA)  (qf,0011,Z)
- paso 2: (q0,11,ZAA)
- paso 3: (q1,1,ZA)
- paso 4: (q0,1,Z)
- paso 5: (q1,λ,ZB)  (qf,1,Z)
- paso 6: (q0,λ,ZBB)

</details>


### Ejercicio 348 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para las cadenas de {0,1}* en las que todo prefijo tiene al menos tantos ceros como unos.

**Lenguaje.** L = {w ∈ {0,1}* : todo prefijo tiene #₀ ≥ #₁}.

*Nota.* λ pertenece al lenguaje (no hay prefijo que lo viole).

#### Diseño

Un solo estado (q0, también final). Cada 0 apila una X: la pila cuenta los ceros que sobran. Cada 1 desapila una X; si no hay ninguna (tope Z) no existe transición y el autómata se bloquea: ese prefijo tiene más unos que ceros. Como se acepta en q0 con cualquier contenido de la pila, λ y todas las cadenas que nunca se bloquean pertenecen al lenguaje.

| Componente | Valor |
|---|---|
| Estados Q | q0 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | q0 |
| Criterio de aceptación | por estado final |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | 0 | Z | q0 | XZ | push(X) |
| q0 | 0 | X | q0 | XX | push(X) |
| q0 | 1 | X | q0 | λ | pop(X) |

#### Captura de JFLAP

![Ej_348_prefijos_con_mas_ceros dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_348_prefijos_con_mas_ceros.png)

Archivo para JFLAP: [`pilas/Ej_348_prefijos_con_mas_ceros.jff`](../../pilas/Ej_348_prefijos_con_mas_ceros.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| λ | pertenece | acepta | acepta |
| 0 | pertenece | acepta | acepta |
| 01 | pertenece | acepta | acepta |
| 0011 | pertenece | acepta | acepta |
| 0101 | pertenece | acepta | acepta |
| 00100 | pertenece | acepta | acepta |
| 001011 | pertenece | acepta | acepta |
| 0010110 | pertenece | acepta | acepta |
| 1 | no pertenece | rechaza | rechaza |
| 10 | no pertenece | rechaza | rechaza |
| 011 | no pertenece | rechaza | rechaza |
| 0110 | no pertenece | rechaza | rechaza |
| 0110110 | no pertenece | rechaza | rechaza |
| 1100 | no pertenece | rechaza | rechaza |
| 00111 | no pertenece | rechaza | rechaza |
| 01011 | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`0011` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      0011               Z     configuración inicial
q0      011                ZX    push(X) al leer 0
q0      11                 ZXX   push(X) al leer 0
q0      1                  ZX    pop(X) al leer 1
q0      λ                  Z     pop(X) al leer 1
```

Resultado: se consumió toda la cadena y se llegó al estado final q0.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,0011,Z)
- paso 1: (q0,011,ZX)
- paso 2: (q0,11,ZXX)
- paso 3: (q0,1,ZX)
- paso 4: (q0,λ,Z)

</details>

**`0110` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      0110               Z     configuración inicial
q0      110                ZX    push(X) al leer 0
q0      10                 Z     pop(X) al leer 1
```

Resultado: este recorrido se bloquea en q0 con «10» sin leer; ninguna de las 3 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,0110,Z)
- paso 1: (q0,110,ZX)
- paso 2: (q0,10,Z)

</details>


### Ejercicio 349 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para L = {aⁿbᵐcⁿ⁺ᵐ : n, m ∈ ℕ}.

**Lenguaje.** L = {aⁿbᵐcⁿ⁺ᵐ : n, m ≥ 0}.

*Nota.* Se toma ℕ = {0, 1, 2, …}.

#### Diseño

Se apila una X por cada a y por cada b y se desapila una por cada c; el estado recuerda en qué fase se está (q0: a, q1: b, q2: c). Si la Z queda al descubierto al terminar, hay exactamente n + m letras c. La λ-transición de q0 a qf cubre la cadena vacía (n = m = 0).

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, qf |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | qf |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XZ | push(X) |
| q0 | a | X | q0 | XX | push(X) |
| q0 | b | Z | q1 | XZ | push(X) |
| q0 | b | X | q1 | XX | push(X) |
| q1 | b | X | q1 | XX | push(X) |
| q0 | c | X | q2 | λ | pop(X) |
| q1 | c | X | q2 | λ | pop(X) |
| q2 | c | X | q2 | λ | pop(X) |
| q0 | λ | Z | qf | Z | nop |
| q2 | λ | Z | qf | Z | nop |

#### Captura de JFLAP

![Ej_349_an_bm_cnm dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_349_an_bm_cnm.png)

Archivo para JFLAP: [`pilas/Ej_349_an_bm_cnm.jff`](../../pilas/Ej_349_an_bm_cnm.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 3,280 cadenas de Σ* de longitud ≤ 7: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| λ | pertenece | acepta | acepta |
| ac | pertenece | acepta | acepta |
| bc | pertenece | acepta | acepta |
| aacc | pertenece | acepta | acepta |
| abcc | pertenece | acepta | acepta |
| aabccc | pertenece | acepta | acepta |
| abbccc | pertenece | acepta | acepta |
| aaaccc | pertenece | acepta | acepta |
| bbbccc | pertenece | acepta | acepta |
| a | no pertenece | rechaza | rechaza |
| b | no pertenece | rechaza | rechaza |
| c | no pertenece | rechaza | rechaza |
| abc | no pertenece | rechaza | rechaza |
| abccc | no pertenece | rechaza | rechaza |
| ccab | no pertenece | rechaza | rechaza |
| aaccc | no pertenece | rechaza | rechaza |
| aabbc | no pertenece | rechaza | rechaza |
| ba | no pertenece | rechaza | rechaza |
| aaacccc | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`abcc` → ACEPTADA.** Camino que acepta (de 2 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      abcc               Z     configuración inicial
q0      bcc                ZX    push(X) al leer a
q1      cc                 ZXX   push(X) al leer b
q2      c                  ZX    pop(X) al leer c
q2      λ                  Z     pop(X) al leer c
qf      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final qf.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abcc,Z)
- paso 1: (q0,bcc,ZX)  (qf,abcc,Z)
- paso 2: (q1,cc,ZXX)
- paso 3: (q2,c,ZX)
- paso 4: (q2,λ,Z)
- paso 5: (qf,λ,Z)

</details>

**`abccc` → RECHAZADA.** Ninguno de los 2 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abccc              Z     configuración inicial
q0      bccc               ZX    push(X) al leer a
q1      ccc                ZXX   push(X) al leer b
q2      cc                 ZX    pop(X) al leer c
q2      c                  Z     pop(X) al leer c
qf      c                  Z     nop (transición λ)
```

Resultado: este recorrido se bloquea en qf con «c» sin leer; ninguna de las 7 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abccc,Z)
- paso 1: (q0,bccc,ZX)  (qf,abccc,Z)
- paso 2: (q1,ccc,ZXX)
- paso 3: (q2,cc,ZX)
- paso 4: (q2,c,Z)
- paso 5: (qf,c,Z)

</details>


### Ejercicio 350 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para L = {ω₁ω₂ : ω₁ ≠ ω₂ᴿ}, donde ω₂ᴿ es ω₂ leída al revés.

**Lenguaje.** L = {ω₁ω₂ : |ω₁| = |ω₂| y ω₁ ≠ ω₂ᴿ}, Σ = {0, 1}.

*Nota.* Se interpreta con |ω₁| = |ω₂| (los no palíndromos de longitud par); ver la documentación.

#### Diseño

Se interpreta con |ω₁| = |ω₂| y Σ = {0, 1} (ver la sección de interpretaciones). q0 apila ω₁ símbolo a símbolo; una λ-transición adivina dónde termina ω₁. q1 compara ω₂ con la pila: como el tope es el último símbolo de ω₁, se compara con ω₂ leída de izquierda a derecha, o sea ω₁ con ω₂ᴿ. Mientras coinciden se queda en q1; en el primer desacuerdo pasa a q2, donde sigue desapilando un símbolo por cada símbolo leído (sin comparar) para que las longitudes sean iguales. Solo q2 llega a qf: si todo coincide, la cadena se rechaza.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, qf |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, 0, 1} |
| Símbolo inicial de la pila | Z |
| Estados finales F | qf |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | 0 | 0 | q0 | 00 | push(0) |
| q0 | 0 | 1 | q0 | 01 | push(0) |
| q0 | 1 | 0 | q0 | 10 | push(1) |
| q0 | 1 | 1 | q0 | 11 | push(1) |
| q0 | 0 | Z | q0 | 0Z | push(0) |
| q0 | 1 | Z | q0 | 1Z | push(1) |
| q0 | λ | λ | q1 | λ | nop |
| q1 | 0 | 0 | q1 | λ | pop(0) |
| q1 | 1 | 1 | q1 | λ | pop(1) |
| q1 | 0 | 1 | q2 | λ | pop(1) |
| q1 | 1 | 0 | q2 | λ | pop(0) |
| q2 | 0 | 0 | q2 | λ | pop(0) |
| q2 | 0 | 1 | q2 | λ | pop(1) |
| q2 | 1 | 0 | q2 | λ | pop(0) |
| q2 | 1 | 1 | q2 | λ | pop(1) |
| q2 | λ | Z | qf | Z | nop |

#### Captura de JFLAP

![Ej_350_w1_distinto_de_w2_inverso dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_350_w1_distinto_de_w2_inverso.png)

Archivo para JFLAP: [`pilas/Ej_350_w1_distinto_de_w2_inverso.jff`](../../pilas/Ej_350_w1_distinto_de_w2_inverso.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| 01 | pertenece | acepta | acepta |
| 10 | pertenece | acepta | acepta |
| 0001 | pertenece | acepta | acepta |
| 0010 | pertenece | acepta | acepta |
| 0111 | pertenece | acepta | acepta |
| 100101 | pertenece | acepta | acepta |
| 001101 | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| 0 | no pertenece | rechaza | rechaza |
| 00 | no pertenece | rechaza | rechaza |
| 11 | no pertenece | rechaza | rechaza |
| 0110 | no pertenece | rechaza | rechaza |
| 1001 | no pertenece | rechaza | rechaza |
| 0000 | no pertenece | rechaza | rechaza |
| 011110 | no pertenece | rechaza | rechaza |
| 101101 | no pertenece | rechaza | rechaza |
| 001100 | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`0010` → ACEPTADA.** Camino que acepta (de 5 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      0010               Z     configuración inicial
q0      010                Z0    push(0) al leer 0
q0      10                 Z00   push(0) al leer 0
q1      10                 Z00   nop (transición λ)
q2      0                  Z0    pop(0) al leer 1
q2      λ                  Z     pop(0) al leer 0
qf      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final qf.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,0010,Z)
- paso 1: (q0,010,Z0)  (q1,0010,Z)
- paso 2: (q0,10,Z00)  (q1,010,Z0)
- paso 3: (q0,0,Z001)  (q1,10,Z)  (q1,10,Z00)
- paso 4: (q0,λ,Z0010)  (q1,0,Z001)  (q2,0,Z0)
- paso 5: (q1,λ,Z0010)  (q2,λ,Z)  (q2,λ,Z00)
- paso 6: (qf,λ,Z)

</details>

**`0110` → RECHAZADA.** Ninguno de los 5 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila   Operación
q0      0110               Z      configuración inicial
q0      110                Z0     push(0) al leer 0
q0      10                 Z01    push(1) al leer 1
q0      0                  Z011   push(1) al leer 1
q0      λ                  Z0110  push(0) al leer 0
q1      λ                  Z0110  nop (transición λ)
```

Resultado: este recorrido consume toda la cadena pero q1 no es final; ninguna de las 15 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,0110,Z)
- paso 1: (q0,110,Z0)  (q1,0110,Z)
- paso 2: (q0,10,Z01)  (q1,110,Z0)
- paso 3: (q0,0,Z011)  (q1,10,Z01)  (q2,10,Z)
- paso 4: (q0,λ,Z0110)  (q1,0,Z0)  (q1,0,Z011)  (qf,10,Z)
- paso 5: (q1,λ,Z)  (q1,λ,Z0110)  (q2,λ,Z01)

</details>


### Ejercicio 351 de la Lista 5

**Enunciado.** Autómata con pila, por estado de aceptación, para L = {ab(ab)ⁿb(ba)ⁿ : n ∈ ℕ}.

**Lenguaje.** L = {ab(ab)ⁿb(ba)ⁿ : n ≥ 0}.

*Nota.* Se toma ℕ = {0, 1, 2, …}.

#### Diseño

Se lee «ab» (q0 → q1 → q2). En q2, una a empieza un bloque «ab» del grupo (ab)ⁿ: se apila una X (q3) y la b regresa a q2. La primera b que llega a q2 sin a antes es la b suelta: pasa a q4. Por cada «ba» final, q4 lee la b desapilando una X y q5 lee la a. Se acepta cuando la pila vuelve a la Z (hay tantos «ba» como «ab»).

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, q3, q4, q5, qf |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | qf |
| Criterio de aceptación | por estado final |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | λ | q1 | λ | nop |
| q1 | b | λ | q2 | λ | nop |
| q2 | a | λ | q3 | X | push(X) |
| q3 | b | λ | q2 | λ | nop |
| q2 | b | λ | q4 | λ | nop |
| q4 | b | X | q5 | λ | pop(X) |
| q5 | a | λ | q4 | λ | nop |
| q4 | λ | Z | qf | Z | nop |

#### Captura de JFLAP

![Ej_351_ab_abn_b_ban dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_351_ab_abn_b_ban.png)

Archivo para JFLAP: [`pilas/Ej_351_ab_abn_b_ban.jff`](../../pilas/Ej_351_ab_abn_b_ban.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 2,047 cadenas de Σ* de longitud ≤ 10: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| abb | pertenece | acepta | acepta |
| ababbba | pertenece | acepta | acepta |
| abababbbaba | pertenece | acepta | acepta |
| ababababbbababa | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| abbba | no pertenece | rechaza | rechaza |
| abab | no pertenece | rechaza | rechaza |
| ababb | no pertenece | rechaza | rechaza |
| abbb | no pertenece | rechaza | rechaza |
| abbbaa | no pertenece | rechaza | rechaza |
| ababbbab | no pertenece | rechaza | rechaza |
| abbab | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`ababbba` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      ababbba            Z     configuración inicial
q1      babbba             Z     nop al leer a
q2      abbba              Z     nop al leer b
q3      bbba               ZX    push(X) al leer a
q2      bba                ZX    nop al leer b
q4      ba                 ZX    nop al leer b
q5      a                  Z     pop(X) al leer b
q4      λ                  Z     nop al leer a
qf      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final qf.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,ababbba,Z)
- paso 1: (q1,babbba,Z)
- paso 2: (q2,abbba,Z)
- paso 3: (q3,bbba,ZX)
- paso 4: (q2,bba,ZX)
- paso 5: (q4,ba,ZX)
- paso 6: (q5,a,Z)
- paso 7: (q4,λ,Z)
- paso 8: (qf,λ,Z)

</details>

**`abbba` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abbba              Z     configuración inicial
q1      bbba               Z     nop al leer a
q2      bba                Z     nop al leer b
q4      ba                 Z     nop al leer b
qf      ba                 Z     nop (transición λ)
```

Resultado: este recorrido se bloquea en qf con «ba» sin leer; ninguna de las 5 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abbba,Z)
- paso 1: (q1,bbba,Z)
- paso 2: (q2,bba,Z)
- paso 3: (q4,ba,Z)
- paso 4: (qf,ba,Z)

</details>


### Ejercicio 355 de la Lista 5

**Enunciado.** Diagrama del autómata P de la Figura 1 (Σ = Γ∖{α₀} = {0,1}, acepta por pila vacía) y sus descripciones instantáneas para ω = 1011.

**Lenguaje.** N(P): el lenguaje que P acepta por pila vacía.

*Nota.* El diagrama es el de la Figura 1; α₀ se escribe Z, como en JFLAP.

#### Diseño

Es el diagrama de la Figura 1 de la Lista 5, tal cual: un solo estado A y acepta por pila vacía. α₀ se escribe Z, como en JFLAP.

| Componente | Valor |
|---|---|
| Estados Q | A |
| Estado inicial q₀ | A |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, 0, 1} |
| Símbolo inicial de la pila | Z |
| Estados finales F | — (no se usan) |
| Criterio de aceptación | por pila vacía |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| A | 0 | Z | A | 00 | pop(Z), push(0), push(0) |
| A | 1 | Z | A | 11 | pop(Z), push(1), push(1) |
| A | 0 | 0 | A | λ | pop(0) |
| A | 0 | 1 | A | 0 | pop(1), push(0) |
| A | 1 | 0 | A | 1 | pop(0), push(1) |
| A | 1 | 1 | A | λ | pop(1) |

#### Captura de JFLAP

![Ej_355_figura_1 dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_355_figura_1.png)

Archivo para JFLAP: [`pilas/Ej_355_figura_1.jff`](../../pilas/Ej_355_figura_1.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Empty Stack»).

#### Pruebas

Estas figuras no definen un lenguaje conocido por su cuenta; el simulador y JFLAP se compararon entre sí con todas las cadenas de {0, 1}* hasta la longitud 5 (63 cadenas) con el mismo veredicto en todas (`evidencias/practica6/jflap_salida.txt`).

#### Procesamiento paso a paso

**`000` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
A       000                Z     configuración inicial
A       00                 00    pop(Z), push(0), push(0) al leer 0
A       0                  0     pop(0) al leer 0
A       λ                  λ     pop(0) al leer 0
```

Resultado: se consumió toda la cadena y la pila quedó vacía.

**`1011` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
A       1011               Z     configuración inicial
A       011                11    pop(Z), push(1), push(1) al leer 1
A       11                 10    pop(1), push(0) al leer 0
A       1                  11    pop(0), push(1) al leer 1
A       λ                  1     pop(1) al leer 1
```

Resultado: este recorrido consume toda la cadena pero la pila no queda vacía (1); ninguna de las 5 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (A,1011,Z)
- paso 1: (A,011,11)
- paso 2: (A,11,10)
- paso 3: (A,1,11)
- paso 4: (A,λ,1)

</details>


### Autómata R del ejercicio 355: el mismo lenguaje por estado final

R se construye a partir del P de la Figura (ejercicio 355) con `pila.pila_vacia_a_estado_final`: estado inicial nuevo `s`, estado final nuevo `f`, el símbolo inicial de P pasa a ser `W` y la `Z` queda como fondo nuevo. L(R) = N(P) (comprobado con todas las cadenas de {0, 1}* hasta la longitud 10 y con JFLAP).

| Componente | Valor |
|---|---|
| Estados Q | s, A, f |
| Estado inicial q₀ | s |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, 0, 1, W} |
| Símbolo inicial de la pila | Z |
| Estados finales F | f |
| Criterio de aceptación | por estado final |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| s | λ | Z | A | WZ | push(W) |
| A | 0 | W | A | 00 | pop(W), push(0), push(0) |
| A | 1 | W | A | 11 | pop(W), push(1), push(1) |
| A | 0 | 0 | A | λ | pop(0) |
| A | 0 | 1 | A | 0 | pop(1), push(0) |
| A | 1 | 0 | A | 1 | pop(0), push(1) |
| A | 1 | 1 | A | λ | pop(1) |
| A | λ | Z | f | Z | nop |

![Ej_355_R_estado_final dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_355_R_estado_final.png)

Archivo para JFLAP: [`pilas/Ej_355_R_estado_final.jff`](../../pilas/Ej_355_R_estado_final.jff).

#### Procesamiento paso a paso

**`000` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
s       000                Z     configuración inicial
A       000                ZW    push(W) (transición λ)
A       00                 Z00   pop(W), push(0), push(0) al leer 0
A       0                  Z0    pop(0) al leer 0
A       λ                  Z     pop(0) al leer 0
f       λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final f.

**`1011` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
s       1011               Z     configuración inicial
A       1011               ZW    push(W) (transición λ)
A       011                Z11   pop(W), push(1), push(1) al leer 1
A       11                 Z10   pop(1), push(0) al leer 0
A       1                  Z11   pop(0), push(1) al leer 1
A       λ                  Z1    pop(1) al leer 1
```

Resultado: este recorrido consume toda la cadena pero A no es final; ninguna de las 6 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (s,1011,Z)
- paso 1: (A,1011,ZW)
- paso 2: (A,011,Z11)
- paso 3: (A,11,Z10)
- paso 4: (A,1,Z11)
- paso 5: (A,λ,Z1)

</details>


### Ejercicio 356 de la Lista 5

**Enunciado.** Diagrama del autómata P de la Figura 2 (Σ = {0,1}, acepta por pila vacía) y sus descripciones instantáneas para ω = 0010001.

**Lenguaje.** N(P): el lenguaje que P acepta por pila vacía.

*Nota.* El diagrama es el de la Figura 2; α₀ se escribe Z, como en JFLAP.

#### Diseño

Es el diagrama de la Figura 2 de la Lista 5, tal cual: dos estados A y B y acepta por pila vacía. α₀ se escribe Z.

| Componente | Valor |
|---|---|
| Estados Q | A, B |
| Estado inicial q₀ | A |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, 0, 1} |
| Símbolo inicial de la pila | Z |
| Estados finales F | — (no se usan) |
| Criterio de aceptación | por pila vacía |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| A | 0 | Z | A | 0 | pop(Z), push(0) |
| A | 1 | Z | A | 1 | pop(Z), push(1) |
| A | 0 | 0 | A | λ | pop(0) |
| A | 0 | 0 | A | 11 | pop(0), push(1), push(1) |
| A | 1 | 1 | A | λ | pop(1) |
| A | 1 | 1 | B | 00 | pop(1), push(0), push(0) |
| A | 0 | 1 | B | λ | pop(1) |
| B | 1 | 1 | B | 11 | push(1) |
| B | 0 | 0 | B | 1 | pop(0), push(1) |
| B | 0 | 0 | A | 00 | push(0) |
| B | 0 | 1 | A | λ | pop(1) |

#### Captura de JFLAP

![Ej_356_figura_2 dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_356_figura_2.png)

Archivo para JFLAP: [`pilas/Ej_356_figura_2.jff`](../../pilas/Ej_356_figura_2.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Empty Stack»).

#### Pruebas

Estas figuras no definen un lenguaje conocido por su cuenta; el simulador y JFLAP se compararon entre sí con todas las cadenas de {0, 1}* hasta la longitud 5 (63 cadenas) con el mismo veredicto en todas (`evidencias/practica6/jflap_salida.txt`).

#### Procesamiento paso a paso

**`0010001` → ACEPTADA.** Camino que acepta (de 10 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
A       0010001            Z     configuración inicial
A       010001             0     pop(Z), push(0) al leer 0
A       10001              11    pop(0), push(1), push(1) al leer 0
B       0001               100   pop(1), push(0), push(0) al leer 1
B       001                101   pop(0), push(1) al leer 0
A       01                 10    pop(1) al leer 0
A       1                  1     pop(0) al leer 0
A       λ                  λ     pop(1) al leer 1
```

Resultado: se consumió toda la cadena y la pila quedó vacía.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (A,0010001,Z)
- paso 1: (A,010001,0)
- paso 2: (A,10001,11)  (A,10001,λ)
- paso 3: (A,0001,1)  (B,0001,100)
- paso 4: (A,001,1000)  (B,001,101)  (B,001,λ)
- paso 5: (A,01,10)  (A,01,100)  (A,01,10011)
- paso 6: (A,1,1)  (A,1,10)  (A,1,1011)  (A,1,111)  (B,1,1001)
- paso 7: (A,λ,101)  (A,λ,11)  (A,λ,λ)  (B,λ,00)  (B,λ,10011)  (B,λ,10100)  (B,λ,1100)

</details>

**`01` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
A       01                 Z     configuración inicial
A       1                  0     pop(Z), push(0) al leer 0
```

Resultado: este recorrido se bloquea en A con «1» sin leer; ninguna de las 2 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (A,01,Z)
- paso 1: (A,1,0)

</details>


### Autómata R del ejercicio 356: el mismo lenguaje por estado final

R se construye a partir del P de la Figura (ejercicio 356) con `pila.pila_vacia_a_estado_final`: estado inicial nuevo `s`, estado final nuevo `f`, el símbolo inicial de P pasa a ser `W` y la `Z` queda como fondo nuevo. L(R) = N(P) (comprobado con todas las cadenas de {0, 1}* hasta la longitud 10 y con JFLAP).

| Componente | Valor |
|---|---|
| Estados Q | s, A, B, f |
| Estado inicial q₀ | s |
| Alfabeto de entrada Σ | {0, 1} |
| Alfabeto de pila Γ | {Z, 0, 1, W} |
| Símbolo inicial de la pila | Z |
| Estados finales F | f |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| s | λ | Z | A | WZ | push(W) |
| A | 0 | W | A | 0 | pop(W), push(0) |
| A | 1 | W | A | 1 | pop(W), push(1) |
| A | 0 | 0 | A | λ | pop(0) |
| A | 0 | 0 | A | 11 | pop(0), push(1), push(1) |
| A | 1 | 1 | A | λ | pop(1) |
| A | 1 | 1 | B | 00 | pop(1), push(0), push(0) |
| A | 0 | 1 | B | λ | pop(1) |
| B | 1 | 1 | B | 11 | push(1) |
| B | 0 | 0 | B | 1 | pop(0), push(1) |
| B | 0 | 0 | A | 00 | push(0) |
| B | 0 | 1 | A | λ | pop(1) |
| A | λ | Z | f | Z | nop |
| B | λ | Z | f | Z | nop |

![Ej_356_R_estado_final dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_356_R_estado_final.png)

Archivo para JFLAP: [`pilas/Ej_356_R_estado_final.jff`](../../pilas/Ej_356_R_estado_final.jff).

#### Procesamiento paso a paso

**`0010001` → ACEPTADA.** Camino que acepta (de 10 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
s       0010001            Z     configuración inicial
A       0010001            ZW    push(W) (transición λ)
A       010001             Z0    pop(W), push(0) al leer 0
A       10001              Z11   pop(0), push(1), push(1) al leer 0
B       0001               Z100  pop(1), push(0), push(0) al leer 1
B       001                Z101  pop(0), push(1) al leer 0
A       01                 Z10   pop(1) al leer 0
A       1                  Z1    pop(0) al leer 0
A       λ                  Z     pop(1) al leer 1
f       λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final f.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (s,0010001,Z)
- paso 1: (A,0010001,ZW)
- paso 2: (A,010001,Z0)
- paso 3: (A,10001,Z)  (A,10001,Z11)
- paso 4: (A,0001,Z1)  (B,0001,Z100)  (f,10001,Z)
- paso 5: (A,001,Z1000)  (B,001,Z)  (B,001,Z101)
- paso 6: (A,01,Z10)  (A,01,Z100)  (A,01,Z10011)  (f,001,Z)
- paso 7: (A,1,Z1)  (A,1,Z10)  (A,1,Z1011)  (A,1,Z111)  (B,1,Z1001)
- paso 8: (A,λ,Z)  (A,λ,Z101)  (A,λ,Z11)  (B,λ,Z00)  (B,λ,Z10011)  (B,λ,Z10100)  (B,λ,Z1100)
- paso 9: (f,λ,Z)

</details>

**`01` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
s       01                 Z     configuración inicial
A       01                 ZW    push(W) (transición λ)
A       1                  Z0    pop(W), push(0) al leer 0
```

Resultado: este recorrido se bloquea en A con «1» sin leer; ninguna de las 3 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (s,01,Z)
- paso 1: (A,01,ZW)
- paso 2: (A,1,Z0)

</details>


### Ejercicio 357 de la Lista 5

**Enunciado.** PDA que acepte por pila vacía L = {aⁿbᵐaⁿ : m, n ≥ 1}.

**Lenguaje.** L = {aⁿbᵐaⁿ : m, n ≥ 1}.

#### Diseño

Cada a del principio apila una X; las b se leen sin cambiar la pila (la b solo se puede leer con una X en el tope, lo que obliga a que haya al menos una a antes) y las a finales desapilan una X cada una. Cuando solo queda la Z, una λ-transición la desapila y la pila queda vacía. Con m ≥ 1 y n ≥ 1 se garantiza que hay b y a de cada tipo.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, q3 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | — (no se usan) |
| Criterio de aceptación | por pila vacía |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XZ | push(X) |
| q0 | a | X | q0 | XX | push(X) |
| q0 | b | X | q1 | X | nop |
| q1 | b | X | q1 | X | nop |
| q1 | a | X | q2 | λ | pop(X) |
| q2 | a | X | q2 | λ | pop(X) |
| q2 | λ | Z | q3 | λ | pop(Z) |

#### Captura de JFLAP

![Ej_357_an_bm_an_pila_vacia dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_357_an_bm_an_pila_vacia.png)

Archivo para JFLAP: [`pilas/Ej_357_an_bm_an_pila_vacia.jff`](../../pilas/Ej_357_an_bm_an_pila_vacia.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Empty Stack»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| aba | pertenece | acepta | acepta |
| abba | pertenece | acepta | acepta |
| aabaa | pertenece | acepta | acepta |
| aabbaa | pertenece | acepta | acepta |
| aaabbbaaa | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| a | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| aa | no pertenece | rechaza | rechaza |
| abab | no pertenece | rechaza | rechaza |
| abaa | no pertenece | rechaza | rechaza |
| aab | no pertenece | rechaza | rechaza |
| baa | no pertenece | rechaza | rechaza |
| aabba | no pertenece | rechaza | rechaza |
| abbbaa | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`abba` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abba               Z     configuración inicial
q0      bba                ZX    push(X) al leer a
q1      ba                 ZX    nop al leer b
q1      a                  ZX    nop al leer b
q2      λ                  Z     pop(X) al leer a
q3      λ                  λ     pop(Z) (transición λ)
```

Resultado: se consumió toda la cadena y la pila quedó vacía.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abba,Z)
- paso 1: (q0,bba,ZX)
- paso 2: (q1,ba,ZX)
- paso 3: (q1,a,ZX)
- paso 4: (q2,λ,Z)
- paso 5: (q3,λ,λ)

</details>

**`abaa` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abaa               Z     configuración inicial
q0      baa                ZX    push(X) al leer a
q1      aa                 ZX    nop al leer b
q2      a                  Z     pop(X) al leer a
q3      a                  λ     pop(Z) (transición λ)
```

Resultado: este recorrido se bloquea en q3 con «a» sin leer; ninguna de las 5 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abaa,Z)
- paso 1: (q0,baa,ZX)
- paso 2: (q1,aa,ZX)
- paso 3: (q2,a,Z)
- paso 4: (q3,a,λ)

</details>


### Ejercicio 358 de la Lista 5

**Enunciado.** PDA que acepte por pila vacía L = {aⁿb²ⁿ : n ≥ 1}.

**Lenguaje.** L = {aⁿb²ⁿ : n ≥ 1}.

#### Diseño

Cada a apila dos X (con la Z: «XXZ»; con una X en el tope: «XXX») y cada b desapila una; al llegar a la Z una λ-transición la desapila. Se vacía la pila exactamente cuando hay 2n letras b.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | — (no se usan) |
| Criterio de aceptación | por pila vacía |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XXZ | push(X), push(X) |
| q0 | a | X | q0 | XXX | push(X), push(X) |
| q0 | b | X | q1 | λ | pop(X) |
| q1 | b | X | q1 | λ | pop(X) |
| q1 | λ | Z | q2 | λ | pop(Z) |

#### Captura de JFLAP

![Ej_358_an_b2n_pila_vacia dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_358_an_b2n_pila_vacia.png)

Archivo para JFLAP: [`pilas/Ej_358_an_b2n_pila_vacia.jff`](../../pilas/Ej_358_an_b2n_pila_vacia.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Empty Stack»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| abb | pertenece | acepta | acepta |
| aabbbb | pertenece | acepta | acepta |
| aaabbbbbb | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| a | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| abbb | no pertenece | rechaza | rechaza |
| aabbb | no pertenece | rechaza | rechaza |
| aabbbbb | no pertenece | rechaza | rechaza |
| bba | no pertenece | rechaza | rechaza |
| abab | no pertenece | rechaza | rechaza |
| bb | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`aabbbb` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila   Operación
q0      aabbbb             Z      configuración inicial
q0      abbbb              ZXX    push(X), push(X) al leer a
q0      bbbb               ZXXXX  push(X), push(X) al leer a
q1      bbb                ZXXX   pop(X) al leer b
q1      bb                 ZXX    pop(X) al leer b
q1      b                  ZX     pop(X) al leer b
q1      λ                  Z      pop(X) al leer b
q2      λ                  λ      pop(Z) (transición λ)
```

Resultado: se consumió toda la cadena y la pila quedó vacía.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabbbb,Z)
- paso 1: (q0,abbbb,ZXX)
- paso 2: (q0,bbbb,ZXXXX)
- paso 3: (q1,bbb,ZXXX)
- paso 4: (q1,bb,ZXX)
- paso 5: (q1,b,ZX)
- paso 6: (q1,λ,Z)
- paso 7: (q2,λ,λ)

</details>

**`aabbb` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila   Operación
q0      aabbb              Z      configuración inicial
q0      abbb               ZXX    push(X), push(X) al leer a
q0      bbb                ZXXXX  push(X), push(X) al leer a
q1      bb                 ZXXX   pop(X) al leer b
q1      b                  ZXX    pop(X) al leer b
q1      λ                  ZX     pop(X) al leer b
```

Resultado: este recorrido consume toda la cadena pero la pila no queda vacía (ZX); ninguna de las 6 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabbb,Z)
- paso 1: (q0,abbb,ZXX)
- paso 2: (q0,bbb,ZXXXX)
- paso 3: (q1,bb,ZXXX)
- paso 4: (q1,b,ZXX)
- paso 5: (q1,λ,ZX)

</details>


### Ejercicio 359 de la Lista 5

**Enunciado.** PDA que acepte por pila vacía L = {aᵐbᵐcⁿ : m, n ≥ 1}.

**Lenguaje.** L = {aᵐbᵐcⁿ : m, n ≥ 1}.

#### Diseño

Cada a apila una X, cada b desapila una (así que m b) y, con la Z al descubierto, las c se leen sin tocar la pila (al menos una para llegar a q2). Una λ-transición final desapila la Z.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, q3 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b, c} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | — (no se usan) |
| Criterio de aceptación | por pila vacía |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XZ | push(X) |
| q0 | a | X | q0 | XX | push(X) |
| q0 | b | X | q1 | λ | pop(X) |
| q1 | b | X | q1 | λ | pop(X) |
| q1 | c | Z | q2 | Z | nop |
| q2 | c | Z | q2 | Z | nop |
| q2 | λ | Z | q3 | λ | pop(Z) |

#### Captura de JFLAP

![Ej_359_am_bm_cn_pila_vacia dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_359_am_bm_cn_pila_vacia.png)

Archivo para JFLAP: [`pilas/Ej_359_am_bm_cn_pila_vacia.jff`](../../pilas/Ej_359_am_bm_cn_pila_vacia.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Empty Stack»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 3,280 cadenas de Σ* de longitud ≤ 7: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| abc | pertenece | acepta | acepta |
| abcc | pertenece | acepta | acepta |
| aabbc | pertenece | acepta | acepta |
| aabbcc | pertenece | acepta | acepta |
| aaabbbccc | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| c | no pertenece | rechaza | rechaza |
| aabc | no pertenece | rechaza | rechaza |
| abbc | no pertenece | rechaza | rechaza |
| abcab | no pertenece | rechaza | rechaza |
| aabbb | no pertenece | rechaza | rechaza |
| cab | no pertenece | rechaza | rechaza |
| acb | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`aabbc` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      aabbc              Z     configuración inicial
q0      abbc               ZX    push(X) al leer a
q0      bbc                ZXX   push(X) al leer a
q1      bc                 ZX    pop(X) al leer b
q1      c                  Z     pop(X) al leer b
q2      λ                  Z     nop al leer c
q3      λ                  λ     pop(Z) (transición λ)
```

Resultado: se consumió toda la cadena y la pila quedó vacía.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabbc,Z)
- paso 1: (q0,abbc,ZX)
- paso 2: (q0,bbc,ZXX)
- paso 3: (q1,bc,ZX)
- paso 4: (q1,c,Z)
- paso 5: (q2,λ,Z)
- paso 6: (q3,λ,λ)

</details>

**`aabc` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      aabc               Z     configuración inicial
q0      abc                ZX    push(X) al leer a
q0      bc                 ZXX   push(X) al leer a
q1      c                  ZX    pop(X) al leer b
```

Resultado: este recorrido se bloquea en q1 con «c» sin leer; ninguna de las 4 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabc,Z)
- paso 1: (q0,abc,ZX)
- paso 2: (q0,bc,ZXX)
- paso 3: (q1,c,ZX)

</details>


### Ejercicio 360 de la Lista 5

**Enunciado.** PDA que acepte por estado final L = {aⁿbᵐaⁿ : m, n ≥ 1}.

**Lenguaje.** L = {aⁿbᵐaⁿ : m, n ≥ 1}.

#### Diseño

El mismo autómata del ejercicio 357 con el criterio por estado final: en lugar de desapilar la Z, la λ-transición final la deja y pasa al estado final qf.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2, qf |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | qf |
| Criterio de aceptación | por estado final |
| Determinista | sí |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XZ | push(X) |
| q0 | a | X | q0 | XX | push(X) |
| q0 | b | X | q1 | X | nop |
| q1 | b | X | q1 | X | nop |
| q1 | a | X | q2 | λ | pop(X) |
| q2 | a | X | q2 | λ | pop(X) |
| q2 | λ | Z | qf | Z | nop |

#### Captura de JFLAP

![Ej_360_an_bm_an_estado_final dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_360_an_bm_an_estado_final.png)

Archivo para JFLAP: [`pilas/Ej_360_an_bm_an_estado_final.jff`](../../pilas/Ej_360_an_bm_an_estado_final.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| aba | pertenece | acepta | acepta |
| abba | pertenece | acepta | acepta |
| aabaa | pertenece | acepta | acepta |
| aabbaa | pertenece | acepta | acepta |
| aaabbbaaa | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| a | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| aa | no pertenece | rechaza | rechaza |
| abab | no pertenece | rechaza | rechaza |
| abaa | no pertenece | rechaza | rechaza |
| aab | no pertenece | rechaza | rechaza |
| baa | no pertenece | rechaza | rechaza |
| aabba | no pertenece | rechaza | rechaza |
| abbbaa | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`abba` → ACEPTADA.** Único recorrido, que acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abba               Z     configuración inicial
q0      bba                ZX    push(X) al leer a
q1      ba                 ZX    nop al leer b
q1      a                  ZX    nop al leer b
q2      λ                  Z     pop(X) al leer a
qf      λ                  Z     nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final qf.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abba,Z)
- paso 1: (q0,bba,ZX)
- paso 2: (q1,ba,ZX)
- paso 3: (q1,a,ZX)
- paso 4: (q2,λ,Z)
- paso 5: (qf,λ,Z)

</details>

**`abaa` → RECHAZADA.** Único recorrido, que no acepta:

```text
Estado  Entrada pendiente  Pila  Operación
q0      abaa               Z     configuración inicial
q0      baa                ZX    push(X) al leer a
q1      aa                 ZX    nop al leer b
q2      a                  Z     pop(X) al leer a
qf      a                  Z     nop (transición λ)
```

Resultado: este recorrido se bloquea en qf con «a» sin leer; ninguna de las 5 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,abaa,Z)
- paso 1: (q0,baa,ZX)
- paso 2: (q1,aa,ZX)
- paso 3: (q2,a,Z)
- paso 4: (qf,a,Z)

</details>


### Ejercicio 361(a) de la Lista 5: gramática

**Lenguaje.** L = {aᵐbⁿ : n < m}. Una cadena de L es aʲ · a · aᵏbᵏ con j, k ≥ 0 (hay al menos una a de más).

```text
S → aS | aT
T → aTb | λ
```

- `T → aTb | λ` genera aᵏbᵏ (k ≥ 0).
- `S → aT` coloca una a de más delante de aᵏbᵏ y `S → aS` agrega las demás a.

Se comparó la gramática (con Earley, `gramaticas.py`) con la definición del lenguaje en las 1,023 cadenas de {a, b}* de longitud ≤ 9, de las que 25 pertenecen: sin diferencias. Archivo para JFLAP: [`gramaticas/ej361a.jff`](../../gramaticas/ej361a.jff).

Derivación de `aaabb` (m = 3, n = 2): S ⇒ aT ⇒ aaTb ⇒ aaaTbb ⇒ aaabb (con T → aTb dos veces y T → λ). Derivación de `aaaab` (m = 4, n = 1): S ⇒ aS ⇒ aaT ⇒ aaaTb ⇒ aaaab.


### Ejercicio 361(b) de la Lista 5

**Enunciado.** PDA que acepte por pila vacía L = {aᵐbⁿ : n < m}.

**Lenguaje.** L = {aᵐbⁿ : n < m}.

#### Diseño

Se apila una X por cada a y se desapila una por cada b. Al terminar las b (o sin ninguna) hay que quitar al menos una X más: la λ-transición que desapila una X (de q0 o de q1) solo existe si queda una a sin pareja, o sea si n < m; después q2 vacía toda la pila (X y Z).

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | — (no se usan) |
| Criterio de aceptación | por pila vacía |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XZ | push(X) |
| q0 | a | X | q0 | XX | push(X) |
| q0 | b | X | q1 | λ | pop(X) |
| q1 | b | X | q1 | λ | pop(X) |
| q0 | λ | X | q2 | λ | pop(X) |
| q1 | λ | X | q2 | λ | pop(X) |
| q2 | λ | X | q2 | λ | pop(X) |
| q2 | λ | Z | q2 | λ | pop(Z) |

#### Captura de JFLAP

![Ej_361b_am_bn_n_menor_que_m_pila_vacia dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_361b_am_bn_n_menor_que_m_pila_vacia.png)

Archivo para JFLAP: [`pilas/Ej_361b_am_bn_n_menor_que_m_pila_vacia.jff`](../../pilas/Ej_361b_am_bn_n_menor_que_m_pila_vacia.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Empty Stack»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| a | pertenece | acepta | acepta |
| aa | pertenece | acepta | acepta |
| aab | pertenece | acepta | acepta |
| aaab | pertenece | acepta | acepta |
| aaabb | pertenece | acepta | acepta |
| aaaabb | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| b | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| aabb | no pertenece | rechaza | rechaza |
| abb | no pertenece | rechaza | rechaza |
| ba | no pertenece | rechaza | rechaza |
| aba | no pertenece | rechaza | rechaza |
| bbaa | no pertenece | rechaza | rechaza |
| aaabbb | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`aaab` → ACEPTADA.** Camino que acepta (de 4 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      aaab               Z     configuración inicial
q0      aab                ZX    push(X) al leer a
q0      ab                 ZXX   push(X) al leer a
q0      b                  ZXXX  push(X) al leer a
q1      λ                  ZXX   pop(X) al leer b
q2      λ                  ZX    pop(X) (transición λ)
q2      λ                  Z     pop(X) (transición λ)
q2      λ                  λ     pop(Z) (transición λ)
```

Resultado: se consumió toda la cadena y la pila quedó vacía.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aaab,Z)
- paso 1: (q0,aab,ZX)
- paso 2: (q0,ab,ZXX)  (q2,aab,Z)
- paso 3: (q0,b,ZXXX)  (q2,aab,λ)  (q2,ab,ZX)
- paso 4: (q1,λ,ZXX)  (q2,ab,Z)  (q2,b,ZXX)
- paso 5: (q2,ab,λ)  (q2,b,ZX)  (q2,λ,ZX)
- paso 6: (q2,b,Z)  (q2,λ,Z)
- paso 7: (q2,b,λ)  (q2,λ,λ)

</details>

**`aabb` → RECHAZADA.** Ninguno de los 4 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila  Operación
q0      aabb               Z     configuración inicial
q0      abb                ZX    push(X) al leer a
q0      bb                 ZXX   push(X) al leer a
q1      b                  ZX    pop(X) al leer b
q1      λ                  Z     pop(X) al leer b
```

Resultado: este recorrido consume toda la cadena pero la pila no queda vacía (Z); ninguna de las 12 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabb,Z)
- paso 1: (q0,abb,ZX)
- paso 2: (q0,bb,ZXX)  (q2,abb,Z)
- paso 3: (q1,b,ZX)  (q2,abb,λ)  (q2,bb,ZX)
- paso 4: (q1,λ,Z)  (q2,b,Z)  (q2,bb,Z)
- paso 5: (q2,b,λ)  (q2,bb,λ)

</details>


### Ejercicio 361(c) de la Lista 5

**Enunciado.** PDA que acepte por estado final L = {aᵐbⁿ : n < m}.

**Lenguaje.** L = {aᵐbⁿ : n < m}.

#### Diseño

Igual que 361(b), pero en lugar de vaciar la pila la λ-transición solo verifica que en el tope haya una X (queda una a sin pareja) y pasa al estado final q2, que no tiene transiciones de salida: solo acepta si ya se leyó toda la cadena.

| Componente | Valor |
|---|---|
| Estados Q | q0, q1, q2 |
| Estado inicial q₀ | q0 |
| Alfabeto de entrada Σ | {a, b} |
| Alfabeto de pila Γ | {Z, X} |
| Símbolo inicial de la pila | Z |
| Estados finales F | q2 |
| Criterio de aceptación | por estado final |
| Determinista | no |

#### Transiciones

| Desde | Lee | Retira | Hacia | Apila | Operación |
|---|---|---|---|---|---|
| q0 | a | Z | q0 | XZ | push(X) |
| q0 | a | X | q0 | XX | push(X) |
| q0 | b | X | q1 | λ | pop(X) |
| q1 | b | X | q1 | λ | pop(X) |
| q0 | λ | X | q2 | X | nop |
| q1 | λ | X | q2 | X | nop |

#### Captura de JFLAP

![Ej_361c_am_bn_n_menor_que_m_estado_final dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_361c_am_bn_n_menor_que_m_estado_final.png)

Archivo para JFLAP: [`pilas/Ej_361c_am_bn_n_menor_que_m_estado_final.jff`](../../pilas/Ej_361c_am_bn_n_menor_que_m_estado_final.jff) (se abre con *File → Open*; para probar cadenas, *Input → Step by State…* o *Fast Run…* y elegir «Final State»).

#### Pruebas

Se comparó el autómata con la definición del lenguaje en las 511 cadenas de Σ* de longitud ≤ 8: sin diferencias. JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 (ver `evidencias/practica6/jflap_salida.txt`).

| Cadena | Según el lenguaje | Simulador | JFLAP |
|---|---|---|---|
| a | pertenece | acepta | acepta |
| aa | pertenece | acepta | acepta |
| aab | pertenece | acepta | acepta |
| aaab | pertenece | acepta | acepta |
| aaabb | pertenece | acepta | acepta |
| aaaabb | pertenece | acepta | acepta |
| λ | no pertenece | rechaza | rechaza |
| b | no pertenece | rechaza | rechaza |
| ab | no pertenece | rechaza | rechaza |
| aabb | no pertenece | rechaza | rechaza |
| abb | no pertenece | rechaza | rechaza |
| ba | no pertenece | rechaza | rechaza |
| aba | no pertenece | rechaza | rechaza |
| bbaa | no pertenece | rechaza | rechaza |
| aaabbb | no pertenece | rechaza | rechaza |

#### Procesamiento paso a paso

**`aaab` → ACEPTADA.** Camino que acepta (de 4 recorridos distintos):

```text
Estado  Entrada pendiente  Pila  Operación
q0      aaab               Z     configuración inicial
q0      aab                ZX    push(X) al leer a
q0      ab                 ZXX   push(X) al leer a
q0      b                  ZXXX  push(X) al leer a
q1      λ                  ZXX   pop(X) al leer b
q2      λ                  ZXX   nop (transición λ)
```

Resultado: se consumió toda la cadena y se llegó al estado final q2.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aaab,Z)
- paso 1: (q0,aab,ZX)
- paso 2: (q0,ab,ZXX)  (q2,aab,ZX)
- paso 3: (q0,b,ZXXX)  (q2,ab,ZXX)
- paso 4: (q1,λ,ZXX)  (q2,b,ZXXX)
- paso 5: (q2,λ,ZXX)

</details>

**`aabb` → RECHAZADA.** Ninguno de los 4 recorridos acepta; se muestra el que más entrada consumió:

```text
Estado  Entrada pendiente  Pila  Operación
q0      aabb               Z     configuración inicial
q0      abb                ZX    push(X) al leer a
q0      bb                 ZXX   push(X) al leer a
q1      b                  ZX    pop(X) al leer b
q1      λ                  Z     pop(X) al leer b
```

Resultado: este recorrido consume toda la cadena pero q1 no es final; ninguna de las 8 configuraciones alcanzables consume toda la cadena y cumple el criterio.

<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>

Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, JFLAP explora todas a la vez.

- paso 0: (q0,aabb,Z)
- paso 1: (q0,abb,ZX)
- paso 2: (q0,bb,ZXX)  (q2,abb,ZX)
- paso 3: (q1,b,ZX)  (q2,bb,ZXX)
- paso 4: (q1,λ,Z)  (q2,b,ZX)

</details>
