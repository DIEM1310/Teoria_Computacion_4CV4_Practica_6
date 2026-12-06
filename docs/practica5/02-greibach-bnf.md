# Ejercicio 2. Forma Normal de Greibach y Forma de Backus-Naur

JFLAP no transforma una gramática a la Forma Normal de Greibach, pero sí la reconoce (*Test for Grammar Type*). Por eso la transformación se hizo a mano, se programó para poder repetirla y se comprobó con la herramienta.

## Método

Se siguió el método clásico de **eliminación de recursividad izquierda** (Greibach, 1965; en la presentación de Hopcroft y Ullman, 1979, sección 4.6, que se cita de memoria y está pendiente de verificar contra el ejemplar, igual que otras secciones de los libros en las prácticas anteriores). Una gramática en la Forma Normal de Greibach tiene todas sus producciones de la forma `A → a α`, con `a` un terminal y `α` una cadena de variables (posiblemente vacía). Los pasos, que son los que implementa `Gramatica.a_gnf`:

1. **Limpieza.** Quitar producciones λ, unitarias y símbolos inútiles (Ejercicio 1). Si la gramática genera λ, se guarda aparte y se agrega al final un inicial nuevo `S' → λ`.
2. **Orden creciente.** Numerar las variables A₁, …, Aₙ. Para i = 1, …, n: (a) en cada `Aᵢ → Aⱼ γ` con j < i, sustituir Aⱼ por todos sus lados derechos (esto es seguro porque ya empiezan con terminal o con una variable de índice mayor que j); (b) si queda recursividad izquierda inmediata, `Aᵢ → Aᵢ α₁ | … | β₁ | …` (las β no empiezan con Aᵢ), se reemplaza con una variable nueva Zᵢ por `Aᵢ → β | β Zᵢ`, `Zᵢ → α | α Zᵢ`. Al terminar, cada producción de Aᵢ empieza con un terminal o con Aⱼ, j > i.
3. **Orden decreciente.** De Aₙ a A₁, sustituir en cada `Aᵢ → Aⱼ γ` (j > i) los lados derechos de Aⱼ; como Aₙ ya empieza con terminal, todas terminan empezando con terminal.
4. **Las Zᵢ.** Sus lados derechos empiezan con un terminal o con una Aⱼ: se sustituyen igual que en el paso 3.
5. **Terminales en medio.** Cada terminal que no esté en la primera posición se reemplaza por una variable `T → t` (como en Chomsky).
6. **Poda.** Se quitan las variables que ya no se alcanzan.

La equivalencia de cada gramática obtenida se comprueba con el reconocedor de Earley (todas las cadenas hasta longitud 8) y con las diez cadenas del Ejercicio 1 en *Multiple Brute Force Parse*. Una cadena de longitud n ≥ 1 se deriva en exactamente n pasos en la Forma Normal de Greibach (cada paso produce un terminal), lo que se comprueba en la última sección.

## Ejercicio 344 de la Lista 5

S → aAB | bBA, A → aA | λ, B → bB | λ. Genera aᵢ bⱼ con i ≥ 1 y j ≥ 0 (S → aAB) o bⱼ aᵢ con j ≥ 1 e i ≥ 0 (S → bBA). No genera λ.

**Gramática original**

```text
S → aAB | bBA
A → aA | λ
B → bB | λ
```

**Etapas del método**

| Paso | Etapa | Gramática después de la etapa |
| --- | --- | --- |
| 0 | Gramática original | S → aAB \| bBA<br>A → aA \| λ<br>B → bB \| λ |
| 1 | Eliminación de producciones λ | S → aAB \| aA \| aB \| a \| bBA \| bB \| bA \| b<br>A → aA \| a<br>B → bB \| b |
| 2 | Etapa 2, variable S (A1) (sin cambios) | S → aAB \| aA \| aB \| a \| bBA \| bB \| bA \| b<br>A → aA \| a<br>B → bB \| b |
| 3 | Etapa 2, variable A (A2) (sin cambios) | S → aAB \| aA \| aB \| a \| bBA \| bB \| bA \| b<br>A → aA \| a<br>B → bB \| b |
| 4 | Etapa 2, variable B (A3) (sin cambios) | S → aAB \| aA \| aB \| a \| bBA \| bB \| bA \| b<br>A → aA \| a<br>B → bB \| b |
| 5 | Etapa 3: sustituciones de An a A1 | S → aAB \| aA \| aB \| a \| bBA \| bB \| bA \| b<br>A → aA \| a<br>B → bB \| b |

**Forma Normal de Greibach**

```text
S → aAB | aA | aB | a | bBA | bB | bA | b
A → aA | a
B → bB | b
```

Archivos: [gramaticas/ej344_original.jff](../../gramaticas/ej344_original.jff) y [gramaticas/ej344_gnf.jff](../../gramaticas/ej344_gnf.jff).

**Comprobación con JFLAP.** *Test → Test for Grammar Type* sobre el `.jff` de la Forma Normal de Greibach (la acción real de JFLAP):

> «This is a GNF Grammar (also Context-Free Grammar)» (*Test for Grammar Type* sobre `ej344_gnf.jff`)

![Test for Grammar Type sobre la Forma Normal de Greibach, ej344](../../evidencias/practica5/jflap/ej344_gnf_tipo.png)

**Equivalencia con las mismas cadenas del Ejercicio 1** (*Multiple Brute Force Parse* sobre la gramática en Forma Normal de Greibach):

| Cadena | Esperado | Brute Force, Greibach (JFLAP) | Earley, original | Earley, Greibach |
| --- | --- | --- | --- | --- |
| `a` | pertenece | acepta | acepta | acepta |
| `b` | pertenece | acepta | acepta | acepta |
| `ab` | pertenece | acepta | acepta | acepta |
| `aabb` | pertenece | acepta | acepta | acepta |
| `bbaa` | pertenece | acepta | acepta | acepta |
| `aba` | no pertenece | rechaza | rechaza | rechaza |
| `bab` | no pertenece | rechaza | rechaza | rechaza |
| `abab` | no pertenece | rechaza | rechaza | rechaza |
| `baab` | no pertenece | rechaza | rechaza | rechaza |
| `bbaba` | no pertenece | rechaza | rechaza | rechaza |

Las diez cadenas dieron lo esperado en JFLAP: **sí**. Con Earley se compararon todas las cadenas de longitud 0 a 8 (511 cadenas, 72 del lenguaje): **0 diferencias**.

## Gramática propia

La misma gramática propia del Ejercicio 1 (con producciones λ, unitarias, símbolos inútiles y la recursividad izquierda B → Bb).

**Gramática original**

```text
S → aSb | AB | C
A → cA | λ
B → A | Bb | b
C → dC
D → eD | e
```

**Etapas del método**

| Paso | Etapa | Gramática después de la etapa |
| --- | --- | --- |
| 0 | Gramática original | S → aSb \| AB \| C<br>A → cA \| λ<br>B → A \| Bb \| b<br>C → dC<br>D → eD \| e |
| 1 | Eliminación de producciones λ | S → aSb \| ab \| AB \| A \| B \| C<br>A → cA \| c<br>B → A \| Bb \| b<br>C → dC<br>D → eD \| e |
| 2 | Eliminación de producciones unitarias | S → aSb \| ab \| AB \| cA \| c \| Bb \| b \| dC<br>A → cA \| c<br>B → Bb \| b \| cA \| c<br>C → dC<br>D → eD \| e |
| 3 | Eliminación de símbolos inútiles | S → aSb \| ab \| AB \| cA \| c \| Bb \| b<br>A → cA \| c<br>B → Bb \| b \| cA \| c |
| 4 | Etapa 2, variable S (A1) (sin cambios) | S → aSb \| ab \| AB \| cA \| c \| Bb \| b<br>A → cA \| c<br>B → Bb \| b \| cA \| c |
| 5 | Etapa 2, variable A (A2) (sin cambios) | S → aSb \| ab \| AB \| cA \| c \| Bb \| b<br>A → cA \| c<br>B → Bb \| b \| cA \| c |
| 6 | Etapa 2, variable B (A3) (recursividad izquierda en B: variable nueva E) | S → aSb \| ab \| AB \| cA \| c \| Bb \| b<br>A → cA \| c<br>B → b \| cA \| c \| bE \| cAE \| cE<br>E → b \| bE |
| 7 | Etapa 3: sustituciones de An a A1 | S → aSb \| ab \| cAB \| cB \| cA \| c \| bb \| cAb \| cb \| bEb \| cAEb \| cEb \| b<br>A → cA \| c<br>B → b \| cA \| c \| bE \| cAE \| cE<br>E → b \| bE |
| 8 | Etapa 4: sustituciones en E | S → aSb \| ab \| cAB \| cB \| cA \| c \| bb \| cAb \| cb \| bEb \| cAEb \| cEb \| b<br>A → cA \| c<br>B → b \| cA \| c \| bE \| cAE \| cE<br>E → b \| bE |
| 9 | Etapa 5: terminales en posiciones que no son la primera | S → aSF \| aF \| cAB \| cB \| cA \| c \| bF \| cAF \| cF \| bEF \| cAEF \| cEF \| b<br>A → cA \| c<br>B → b \| cA \| c \| bE \| cAE \| cE<br>E → b \| bE<br>F → b |
| 10 | λ ∈ L(G): inicial nuevo con S' → λ | G → aSF \| aF \| cAB \| cB \| cA \| c \| bF \| cAF \| cF \| bEF \| cAEF \| cEF \| b \| λ<br>S → aSF \| aF \| cAB \| cB \| cA \| c \| bF \| cAF \| cF \| bEF \| cAEF \| cEF \| b<br>A → cA \| c<br>B → b \| cA \| c \| bE \| cAE \| cE<br>E → b \| bE<br>F → b |

**Forma Normal de Greibach**

```text
G → aSF | aF | cAB | cB | cA | c | bF | cAF | cF | bEF | cAEF | cEF | b | λ
S → aSF | aF | cAB | cB | cA | c | bF | cAF | cF | bEF | cAEF | cEF | b
A → cA | c
B → b | cA | c | bE | cAE | cE
E → b | bE
F → b
```

Archivos: [gramaticas/propia_original.jff](../../gramaticas/propia_original.jff) y [gramaticas/propia_gnf.jff](../../gramaticas/propia_gnf.jff).

**Comprobación con JFLAP.** *Test → Test for Grammar Type* sobre el `.jff` de la Forma Normal de Greibach (la acción real de JFLAP):

> «This is a GNF Grammar (also Context-Free Grammar)» (*Test for Grammar Type* sobre `propia_gnf.jff`)

![Test for Grammar Type sobre la Forma Normal de Greibach, propia](../../evidencias/practica5/jflap/propia_gnf_tipo.png)

**Equivalencia con las mismas cadenas del Ejercicio 1** (*Multiple Brute Force Parse* sobre la gramática en Forma Normal de Greibach):

| Cadena | Esperado | Brute Force, Greibach (JFLAP) | Earley, original | Earley, Greibach |
| --- | --- | --- | --- | --- |
| `ab` | pertenece | acepta | acepta | acepta |
| `abb` | pertenece | acepta | acepta | acepta |
| `cb` | pertenece | acepta | acepta | acepta |
| `aacbb` | pertenece | acepta | acepta | acepta |
| `ccbbb` | pertenece | acepta | acepta | acepta |
| `ba` | no pertenece | rechaza | rechaza | rechaza |
| `aab` | no pertenece | rechaza | rechaza | rechaza |
| `bc` | no pertenece | rechaza | rechaza | rechaza |
| `acab` | no pertenece | rechaza | rechaza | rechaza |
| `abc` | no pertenece | rechaza | rechaza | rechaza |

Las diez cadenas dieron lo esperado en JFLAP: **sí**. Con Earley se compararon todas las cadenas de longitud 0 a 8 (9,841 cadenas, 95 del lenguaje): **0 diferencias**.

## Forma de Backus-Naur

La **Forma de Backus-Naur (BNF)** escribe una gramática con tres convenciones: cada variable entre ángulos (`<S>`), `::=` en lugar de la flecha y `|` para separar las alternativas; los terminales se escriben entre comillas y la cadena vacía como `""`. Es solo otra notación para la misma gramática (Naur, 1960): no cambia el lenguaje ni la restringe.

**Ejercicio 341 en BNF** (`gramaticas/ej341_original.jff` escrita con `Gramatica.a_bnf`):

```text
<S> ::= "a" <A> "b" <B>
<A> ::= "a" <A> | "a"
<B> ::= "b" <B> | "b"
```

**Gramática propia en BNF** (incluye la producción vacía):

```text
<S> ::= "a" <S> "b" | <A> <B> | <C>
<A> ::= "c" <A> | ""
<B> ::= <A> | <B> "b" | "b"
<C> ::= "d" <C>
<D> ::= "e" <D> | "e"
```

Con ella se puede leer el lenguaje directamente: `<A>` es cualquier cantidad de c (cero o más), `<B>` son las b que sobran después de ellas más las que vengan de `<A>` o de `<B>` por la izquierda, y `<S>` encierra el todo entre a's y b's de la misma cantidad.

## Comparación de las tres formas

|  | Forma Normal de Chomsky | Forma Normal de Greibach | Forma de Backus-Naur |
| --- | --- | --- | --- |
| Qué restringe | Todo lado derecho es dos variables (`A → BC`) o un terminal (`A → a`); λ solo como `S → λ` si S no aparece a la derecha. | Todo lado derecho es un terminal seguido de cero o más variables (`A → aα`); λ solo como `S → λ` si S no aparece a la derecha. | Nada: es una notación para escribir cualquier gramática independiente del contexto (variables entre `<>`, `::=`, `|`). |
| Longitud de la derivación de una cadena de longitud n ≥ 1 | Exactamente 2n − 1 pasos (n − 1 que parten y n que producen terminales); el árbol de derivación es binario. | Exactamente n pasos: cada paso produce un terminal, y el terminal más a la izquierda se consume en cada uno. | No hay cota: depende de la gramática (con producciones λ o unitarias una cadena corta puede necesitar muchos pasos). |
| Para qué sirve | Algoritmo CYK (reconocer en tiempo O(n³ · |G|)), demostraciones por inducción sobre árboles binarios y el lema de bombeo para lenguajes independientes del contexto. | Construir un autómata con pila sin transiciones λ que lee un símbolo por paso (cada producción `A → aα` es una transición que lee `a` y apila α) y analizadores descendentes sin recursividad izquierda. | Especificar la sintaxis de lenguajes de programación y protocolos para personas y para generadores de analizadores; es la notación de los manuales de lenguajes (Naur, 1960). |
| Cómo se llega a ella desde una gramática cualquiera | Quitar λ, unitarias e inútiles; terminales a variables; partir los lados derechos largos. | Quitar λ, unitarias e inútiles; eliminar la recursividad izquierda y sustituir hasta que todo empiece con terminal. | Solo se reescribe. |

**Medición de la longitud de la derivación** en las gramáticas de esta práctica (la columna «Original» no tiene una fórmula, por eso se deja en blanco; en las otras dos se contó la derivación real: los nodos internos del árbol de CYK y los pasos de la derivación más a la izquierda en la gramática en Greibach):

| Gramática | Cadena | n | Original | Chomsky | Greibach |
| --- | --- | --- | --- | --- | --- |
| ej343 | `a` | 1 | — | 1 (= 2·1 − 1) | 1 (= 1) |
| ej343 | `abab` | 4 | — | 7 (= 2·4 − 1) | 4 (= 4) |
| ej343 | `abababb` | 7 | — | 13 (= 2·7 − 1) | 7 (= 7) |
| ej343 | `aabababb` | 8 | — | 15 (= 2·8 − 1) | 8 (= 8) |
| ej341 | `aabb` | 4 | — | 7 (= 2·4 − 1) | 4 (= 4) |
| ej341 | `aaabb` | 5 | — | 9 (= 2·5 − 1) | 5 (= 5) |
| ej341 | `aaaabbbb` | 8 | — | 15 (= 2·8 − 1) | 8 (= 8) |
| ej344 | `a` | 1 | — | 1 (= 2·1 − 1) | 1 (= 1) |
| ej344 | `ab` | 2 | — | 3 (= 2·2 − 1) | 2 (= 2) |
| ej344 | `aabb` | 4 | — | 7 (= 2·4 − 1) | 4 (= 4) |
| ej344 | `bbaa` | 4 | — | 7 (= 2·4 − 1) | 4 (= 4) |

**Qué cambia cada forma y a qué costo.** Chomsky multiplica las variables (todas las producciones se parten en dos) pero deja un árbol binario fácil de recorrer; Greibach puede aumentar el número de producciones al sustituir (en la gramática propia, la gramática limpia tiene 13 producciones, la de Chomsky 25 y la de Greibach 38) a cambio de una derivación del largo exacto de la cadena; BNF no transforma nada, solo cambia cómo se escribe.

## Conclusiones del Ejercicio 2

- La Forma Normal de Greibach de 344 solo exigió quitar producciones λ: las producciones ya empiezan con terminal y no hay recursividad izquierda, así que todos los demás pasos del método no cambian nada. Por eso la gramática propia incluye `B → Bb`: ahí sí se ven la recursividad izquierda y la variable nueva.
- JFLAP reconoce la Forma Normal de Greibach (*This is a GNF Grammar*) tanto en 344 como en la gramática propia, incluso con la producción `S' → λ` del inicial nuevo.
- La equivalencia de las dos gramáticas con la original se comprobó con las diez cadenas en JFLAP y con todas las cadenas hasta longitud 8 con Earley, sin diferencias.
