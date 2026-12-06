# Ejercicio 1. Forma Normal de Chomsky con JFLAP

Gramáticas de los ejercicios 341 y 343 de la Lista 5 y una gramática propia con producciones λ, producciones unitarias y símbolos inútiles. Para cada una: captura en JFLAP, *Test for Grammar Type*, *Transform Grammar* etapa por etapa, equivalencia con *Multiple Brute Force Parse*, *CYK Parse* con su árbol de derivación y los archivos `.jff`.

## Cómo se hizo

Se usó **JFLAP 7.1** (Rodger y Finley, 2006). El procedimiento en la interfaz (Anexo del enunciado) es el mismo para las tres gramáticas:

1. *File → New → Grammar*, capturar las producciones (la primera es la del símbolo inicial) y guardar en `.jff`.
2. *Test → Test for Grammar Type*: indica el tipo de la gramática y si ya está en Forma Normal de Chomsky o de Greibach.
3. *Convert → Transform Grammar*: *Remove lambda productions*, *Remove unit productions*, *Remove useless productions* y *Convert to CNF*, cada una con *Do All* / *Proceed* / *Export*.
4. *Input → Multiple Brute Force Parse* sobre la original y la transformada (cinco cadenas que pertenecen y cinco que no), y *Input → CYK Parse* para una cadena.

**Cómo se obtuvieron los resultados que aparecen aquí.** Igual que en la Práctica 3, los resultados salen de ejecutar las clases de `JFLAP7.1.jar` desde la línea de comandos, no a mano: [herramientas/jflap_practica5.js](../../herramientas/jflap_practica5.js) llama a `GrammarChecker`, `LambdaProductionRemover`, `UnitProductionRemover`, `UselessProductionRemover`, `CNFConverter`, `BruteParser` y `CYKParser`, y su salida completa está en [evidencias/practica5/jflap_salida.txt](../../evidencias/practica5/jflap_salida.txt). Las **capturas** las genera [herramientas/jflap_capturas_practica5.js](../../herramientas/jflap_capturas_practica5.js): abre los propios paneles de JFLAP (`GrammarInputPane`, `LambdaPane`, `UnitPane`, `UselessPane`, `ChomskyPane` y el diálogo de `GrammarTypeTestAction`), aplica *Do All* a cada etapa y los dibuja en un PNG. Son, por tanto, imágenes reales de los paneles de JFLAP, pero no capturas de pantalla de su ventana principal; la captura del *CYK Parse* de la interfaz no se automatizó y queda pendiente (ver `PENDIENTES.md`).

Además se programaron en Python puro, en [src/gramaticas.py](../../src/gramaticas.py), las mismas transformaciones (`quitar_lambda`, `quitar_unitarias`, `quitar_inutiles`, `a_cnf`), el algoritmo CYK con árbol de derivación y el reconocedor de Earley, para comprobar a JFLAP con un programa independiente: [tests/test_gramaticas.py](../../tests/test_gramaticas.py) verifica que cada gramática transformada genera el mismo lenguaje que la original.

Archivos de esta práctica: `gramaticas/<clave>_original.jff` (la gramática capturada), `<clave>_cnf_jflap.jff` (la Forma Normal de Chomsky que produce JFLAP) y `<clave>_cnf.jff` (la de este repositorio).

## Ejercicio 341 de la Lista 5

Genera {aⁱ bʲ : i ≥ 2, j ≥ 2}: A deriva aⁿ (n ≥ 1), B deriva bⁿ (n ≥ 1) y S los pega con una a y una b en medio (S → a A b B).

**Gramática capturada en JFLAP**

```text
S → aAbB
A → aA | a
B → bB | b
```

Archivo: [gramaticas/ej341_original.jff](../../gramaticas/ej341_original.jff).

![Gramática ej341 en JFLAP](../../evidencias/practica5/jflap/ej341_1_gramatica.png)

### Test for Grammar Type

Resultado de *Test → Test for Grammar Type* (la acción de JFLAP, ejecutada tal cual): **«This is a Context-Free Grammar»**. Es independiente del contexto y todavía no está en la Forma Normal de Chomsky, por lo que se transforma.

![Test for Grammar Type, ej341](../../evidencias/practica5/jflap/ej341_1_gramatica_tipo.png)

### Transform Grammar, etapa por etapa

JFLAP aplica las etapas en este orden (*Convert → Transform Grammar*). Cada lista siguiente es lo que devuelven las clases de JFLAP después de la etapa; solo se capturó el panel de las etapas en las que la gramática tiene algo que quitar. `src/gramaticas.py` (`Gramatica.a_cnf`) hace las mismas etapas y sus resultados se comparan más abajo.

#### Etapa 1. Eliminación de producciones λ

No hay producciones λ ni variables anulables: no hay nada que hacer y la gramática pasa sin cambios.

#### Etapa 2. Eliminación de producciones unitarias

No hay producciones unitarias (A → B): no hay nada que hacer.

#### Etapa 3. Eliminación de símbolos inútiles

Todas las variables derivan alguna cadena de terminales y se alcanzan desde S: no hay nada que hacer.

#### Etapa 4. Paso a la Forma Normal de Chomsky

Dos pasos: (1) en los lados derechos de longitud ≥ 2 cada terminal t se reemplaza por una variable nueva con la producción `T → t` (JFLAP la llama `B(t)`); (2) un lado derecho `A → B₁B₂…Bₖ` con k > 2 se parte en `A → B₁D`, `D → B₂…Bₖ`, … con variables nuevas (JFLAP las llama `D(1)`, `D(2)`, …).

Resultado de las clases de JFLAP (la ventana *Convert to CNF*, en la captura de abajo, muestra la misma gramática; solo puede cambiar la numeración de las variables `D(k)`):

```text
S → B(a)D(1)
A → a | B(a)A
B → b | B(b)B
B(a) → a
B(b) → b
D(1) → AD(2)
D(2) → B(b)B
```

![Forma Normal de Chomsky, ej341](../../evidencias/practica5/jflap/ej341_5_chomsky.png)

Resultado de `a_cnf` de este repositorio (nombres de una letra, para poder guardarlo en `.jff`):

```text
S → CF
A → CA | a
B → DB | b
C → a
D → b
E → DB
F → AE
```

Archivos: [gramaticas/ej341_cnf_jflap.jff](../../gramaticas/ej341_cnf_jflap.jff) (la transformada por JFLAP, con sus nombres `B(a)`, `D(1)`…) y [gramaticas/ej341_cnf.jff](../../gramaticas/ej341_cnf.jff) (la de este repositorio). Las dos son equivalentes a la original; no son iguales letra por letra porque cada una nombra distinto sus variables nuevas y reparte distinto los pasos de la binarización.

Comprobación de forma: toda producción de la gramática de este repositorio es `A → BC` o `A → a`: **sí**; la de JFLAP pasa `CNFConverter.isChomsky` en todas sus producciones: **sí**.

### Equivalencia: cadenas que pertenecen y cadenas que no

Cinco cadenas del lenguaje y cinco que no lo son, en la gramática original y en la transformada con *Input → Multiple Brute Force Parse* (clase `BruteParser` de JFLAP) y con *Input → CYK Parse* (`CYKParser`); la última columna es el reconocedor de Earley de este repositorio, que no usa ninguna forma normal.

| Cadena | Esperado | Brute Force, original | Brute Force, transformada (JFLAP) | CYK (JFLAP) | Earley, original | Earley, Chomsky de este repositorio |
| --- | --- | --- | --- | --- | --- | --- |
| `aabb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `aaabb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `aabbb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `aaabbb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `aaaabbbb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `ab` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `aab` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `abb` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `bbaa` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `aabba` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |

Las diez cadenas dieron lo esperado en la original y en la transformada: **sí** (salida completa en [evidencias/practica5/jflap_salida.txt](../../evidencias/practica5/jflap_salida.txt)).

Además, con el reconocedor de Earley se compararon **todas** las cadenas de longitud 0 a 8 sobre el alfabeto {a, b}: 511 cadenas, 15 del lenguaje, **0 diferencias** entre la original y la Forma Normal de Chomsky de este repositorio.

### CYK Parse y árbol de derivación de `aaabb`

JFLAP responde que `aaabb` se acepta. Esta es la tabla del algoritmo CYK calculada por `Gramatica.cyk` sobre la Forma Normal de Chomsky de este repositorio (cada celda tiene las variables que derivan la subcadena de esa longitud que empieza en esa posición):

|  | i = 1 (`a`) | i = 2 (`a`) | i = 3 (`a`) | i = 4 (`b`) | i = 5 (`b`) |
| --- | --- | --- | --- | --- | --- |
| longitud 5 | {F, S} |  |  |  |  |
| longitud 4 | {} | {F, S} |  |  |  |
| longitud 3 | {A} | {} | {F} |  |  |
| longitud 2 | {A} | {A} | {} | {B, E} |  |
| longitud 1 | {A, C} | {A, C} | {A, C} | {B, D} | {B, D} |

S ∈ celda de longitud 5: **sí**. Árbol de derivación (una fila por nodo; las hojas son los terminales de la cadena):

```text
S
├── C
│   └── a
└── F
    ├── A
    │   ├── C
    │   │   └── a
    │   └── A
    │       └── a
    └── E
        ├── D
        │   └── b
        └── B
            └── b
```

El árbol tiene 9 nodos internos, que son los pasos de la derivación: 2·5 − 1 = 9, como debe ser en la Forma Normal de Chomsky.

## Ejercicio 343 de la Lista 5

S → abSb | a | aAb, A → bS | aAAb. Todas las producciones de longitud mayor que 2 llevan terminales mezclados con variables, así que hacen falta los dos pasos de Chomsky (terminales a variables y partir los lados derechos largos). Es una gramática ambigua: «abab» se obtiene con S → abSb y con S → aAb.

**Gramática capturada en JFLAP**

```text
S → abSb | a | aAb
A → bS | aAAb
```

Archivo: [gramaticas/ej343_original.jff](../../gramaticas/ej343_original.jff).

![Gramática ej343 en JFLAP](../../evidencias/practica5/jflap/ej343_1_gramatica.png)

### Test for Grammar Type

Resultado de *Test → Test for Grammar Type* (la acción de JFLAP, ejecutada tal cual): **«This is a Context-Free Grammar»**. Es independiente del contexto y todavía no está en la Forma Normal de Chomsky, por lo que se transforma.

![Test for Grammar Type, ej343](../../evidencias/practica5/jflap/ej343_1_gramatica_tipo.png)

### Transform Grammar, etapa por etapa

JFLAP aplica las etapas en este orden (*Convert → Transform Grammar*). Cada lista siguiente es lo que devuelven las clases de JFLAP después de la etapa; solo se capturó el panel de las etapas en las que la gramática tiene algo que quitar. `src/gramaticas.py` (`Gramatica.a_cnf`) hace las mismas etapas y sus resultados se comparan más abajo.

#### Etapa 1. Eliminación de producciones λ

No hay producciones λ ni variables anulables: no hay nada que hacer y la gramática pasa sin cambios.

#### Etapa 2. Eliminación de producciones unitarias

No hay producciones unitarias (A → B): no hay nada que hacer.

#### Etapa 3. Eliminación de símbolos inútiles

Todas las variables derivan alguna cadena de terminales y se alcanzan desde S: no hay nada que hacer.

#### Etapa 4. Paso a la Forma Normal de Chomsky

Dos pasos: (1) en los lados derechos de longitud ≥ 2 cada terminal t se reemplaza por una variable nueva con la producción `T → t` (JFLAP la llama `B(t)`); (2) un lado derecho `A → B₁B₂…Bₖ` con k > 2 se parte en `A → B₁D`, `D → B₂…Bₖ`, … con variables nuevas (JFLAP las llama `D(1)`, `D(2)`, …).

Resultado de las clases de JFLAP (la ventana *Convert to CNF*, en la captura de abajo, muestra la misma gramática; solo puede cambiar la numeración de las variables `D(k)`):

```text
S → a | B(a)D(1) | B(a)D(2)
B(a) → a
B(b) → b
A → B(b)S | B(a)D(3)
D(2) → AB(b)
D(1) → B(b)D(4)
D(4) → SB(b)
D(3) → AD(2)
```

![Forma Normal de Chomsky, ej343](../../evidencias/practica5/jflap/ej343_5_chomsky.png)

Resultado de `a_cnf` de este repositorio (nombres de una letra, para poder guardarlo en `.jff`):

```text
S → BE | a | BF
A → CS | BG
B → a
C → b
D → SC
E → CD
F → AC
G → AF
```

Archivos: [gramaticas/ej343_cnf_jflap.jff](../../gramaticas/ej343_cnf_jflap.jff) (la transformada por JFLAP, con sus nombres `B(a)`, `D(1)`…) y [gramaticas/ej343_cnf.jff](../../gramaticas/ej343_cnf.jff) (la de este repositorio). Las dos son equivalentes a la original; no son iguales letra por letra porque cada una nombra distinto sus variables nuevas y reparte distinto los pasos de la binarización.

Comprobación de forma: toda producción de la gramática de este repositorio es `A → BC` o `A → a`: **sí**; la de JFLAP pasa `CNFConverter.isChomsky` en todas sus producciones: **sí**.

### Equivalencia: cadenas que pertenecen y cadenas que no

Cinco cadenas del lenguaje y cinco que no lo son, en la gramática original y en la transformada con *Input → Multiple Brute Force Parse* (clase `BruteParser` de JFLAP) y con *Input → CYK Parse* (`CYKParser`); la última columna es el reconocedor de Earley de este repositorio, que no usa ninguna forma normal.

| Cadena | Esperado | Brute Force, original | Brute Force, transformada (JFLAP) | CYK (JFLAP) | Earley, original | Earley, Chomsky de este repositorio |
| --- | --- | --- | --- | --- | --- | --- |
| `a` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `abab` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `abababb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `aabababb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `ababababbb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `b` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `ab` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `aab` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `abb` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `baba` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |

Las diez cadenas dieron lo esperado en la original y en la transformada: **sí** (salida completa en [evidencias/practica5/jflap_salida.txt](../../evidencias/practica5/jflap_salida.txt)).

Además, con el reconocedor de Earley se compararon **todas** las cadenas de longitud 0 a 8 sobre el alfabeto {a, b}: 511 cadenas, 4 del lenguaje, **0 diferencias** entre la original y la Forma Normal de Chomsky de este repositorio.

### CYK Parse y árbol de derivación de `abababb`

JFLAP responde que `abababb` se acepta. Esta es la tabla del algoritmo CYK calculada por `Gramatica.cyk` sobre la Forma Normal de Chomsky de este repositorio (cada celda tiene las variables que derivan la subcadena de esa longitud que empieza en esa posición):

|  | i = 1 (`a`) | i = 2 (`b`) | i = 3 (`a`) | i = 4 (`b`) | i = 5 (`a`) | i = 6 (`b`) | i = 7 (`b`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| longitud 7 | {F, S} |  |  |  |  |  |  |
| longitud 6 | {A} | {E, F} |  |  |  |  |  |
| longitud 5 | {} | {A, G} | {D} |  |  |  |  |
| longitud 4 | {S} | {} | {S} | {} |  |  |  |
| longitud 3 | {} | {E, F} | {} | {E, F} | {} |  |  |
| longitud 2 | {D} | {A} | {D} | {A} | {D} | {} |  |
| longitud 1 | {B, S} | {C} | {B, S} | {C} | {B, S} | {C} | {C} |

S ∈ celda de longitud 7: **sí**. Árbol de derivación (una fila por nodo; las hojas son los terminales de la cadena):

```text
S
├── B
│   └── a
└── E
    ├── C
    │   └── b
    └── D
        ├── S
        │   ├── B
        │   │   └── a
        │   └── E
        │       ├── C
        │       │   └── b
        │       └── D
        │           ├── S
        │           │   └── a
        │           └── C
        │               └── b
        └── C
            └── b
```

El árbol tiene 13 nodos internos, que son los pasos de la derivación: 2·7 − 1 = 13, como debe ser en la Forma Normal de Chomsky.

## Gramática propia

Su lenguaje es { aⁿ cⁱ bᵐ : n, i ≥ 0, m ≥ n }. Reúne en una sola gramática lo que pide el enunciado: **producciones λ** (A → λ), **producciones unitarias** (B → A y S → C) y **símbolos inútiles** (C solo se deriva a sí misma con una d, así que no genera ninguna cadena; D genera cadenas con e, pero no se alcanza desde S). Además genera λ (S ⇒ AB ⇒ λ) y tiene recursividad izquierda (B → Bb), que se aprovecha en el Ejercicio 2.

**Gramática capturada en JFLAP**

```text
S → aSb | AB | C
A → cA | λ
B → A | Bb | b
C → dC
D → eD | e
```

Archivo: [gramaticas/propia_original.jff](../../gramaticas/propia_original.jff).

![Gramática propia en JFLAP](../../evidencias/practica5/jflap/propia_1_gramatica.png)

### Test for Grammar Type

Resultado de *Test → Test for Grammar Type* (la acción de JFLAP, ejecutada tal cual): **«This is a Context-Free Grammar»**. Es independiente del contexto y todavía no está en la Forma Normal de Chomsky, por lo que se transforma.

![Test for Grammar Type, propia](../../evidencias/practica5/jflap/propia_1_gramatica_tipo.png)

### Transform Grammar, etapa por etapa

JFLAP aplica las etapas en este orden (*Convert → Transform Grammar*). Cada lista siguiente es lo que devuelven las clases de JFLAP después de la etapa; solo se capturó el panel de las etapas en las que la gramática tiene algo que quitar. `src/gramaticas.py` (`Gramatica.a_cnf`) hace las mismas etapas y sus resultados se comparan más abajo.

#### Etapa 1. Eliminación de producciones λ

Variables que derivan λ (conjunto anulable que calcula JFLAP): **[A, B, S]**. Por cada producción se agregan todas las variantes que resultan de omitir variables anulables, y se quitan las producciones λ.

```text
S → aSb | ab | A | AB | B | C
A → c | cA
B → A | Bb | b
C → dC
D → eD | e
```

![Eliminación de producciones λ](../../evidencias/practica5/jflap/propia_2_lambda.png)

#### Etapa 2. Eliminación de producciones unitarias

Producciones unitarias que quedan tras la etapa 1: `S → A`, `S → B`, `S → C`, `B → A`. Cada variable A hereda todas las producciones no unitarias de las variables a las que llega por unitarias.

```text
S → aSb | ab | AB | c | cA | Bb | b | dC
A → c | cA
B → Bb | b | c | cA
C → dC
D → eD | e
```

![Eliminación de producciones unitarias](../../evidencias/practica5/jflap/propia_3_unitarias.png)

#### Etapa 3. Eliminación de símbolos inútiles

Primero se quitan las variables que no derivan ninguna cadena de terminales (C) y después las que ya no se alcanzan desde S (D). El orden importa: al revés, una variable podría parecer alcanzable solo porque la menciona una producción inútil. (`getUselessVariables` de JFLAP informa [D] sobre la gramática que recibe; la limpieza completa, `getUselessProductionlessGrammar`, quita también las no productivas).

```text
S → aSb | ab | AB | c | cA | Bb | b
A → c | cA
B → Bb | b | c | cA
```

![Eliminación de símbolos inútiles](../../evidencias/practica5/jflap/propia_4_inutiles.png)

#### Etapa 4. Paso a la Forma Normal de Chomsky

Dos pasos: (1) en los lados derechos de longitud ≥ 2 cada terminal t se reemplaza por una variable nueva con la producción `T → t` (JFLAP la llama `B(t)`); (2) un lado derecho `A → B₁B₂…Bₖ` con k > 2 se parte en `A → B₁D`, `D → B₂…Bₖ`, … con variables nuevas (JFLAP las llama `D(1)`, `D(2)`, …).

Resultado de las clases de JFLAP (la ventana *Convert to CNF*, en la captura de abajo, muestra la misma gramática; solo puede cambiar la numeración de las variables `D(k)`):

```text
S → AB | c | b | B(a)B(b) | B(c)A | BB(b) | B(a)D(1)
A → c | B(c)A
B → b | c | BB(b) | B(c)A
B(a) → a
B(b) → b
B(c) → c
D(1) → SB(b)
```

![Forma Normal de Chomsky, propia](../../evidencias/practica5/jflap/propia_5_chomsky.png)

Resultado de `a_cnf` de este repositorio (nombres de una letra, para poder guardarlo en `.jff`):

```text
E → λ | FI | FG | AB | HA | c | BG | b
S → FI | FG | AB | HA | c | BG | b
A → HA | c
B → BG | b | HA | c
F → a
G → b
H → c
I → SG
```

Archivos: [gramaticas/propia_cnf_jflap.jff](../../gramaticas/propia_cnf_jflap.jff) (la transformada por JFLAP, con sus nombres `B(a)`, `D(1)`…) y [gramaticas/propia_cnf.jff](../../gramaticas/propia_cnf.jff) (la de este repositorio). Las dos son equivalentes a la original; no son iguales letra por letra porque cada una nombra distinto sus variables nuevas y reparte distinto los pasos de la binarización.

Comprobación de forma: toda producción de la gramática de este repositorio es `A → BC` o `A → a`: **sí**; la de JFLAP pasa `CNFConverter.isChomsky` en todas sus producciones: **sí**.

### Equivalencia: cadenas que pertenecen y cadenas que no

Cinco cadenas del lenguaje y cinco que no lo son, en la gramática original y en la transformada con *Input → Multiple Brute Force Parse* (clase `BruteParser` de JFLAP) y con *Input → CYK Parse* (`CYKParser`); la última columna es el reconocedor de Earley de este repositorio, que no usa ninguna forma normal.

| Cadena | Esperado | Brute Force, original | Brute Force, transformada (JFLAP) | CYK (JFLAP) | Earley, original | Earley, Chomsky de este repositorio |
| --- | --- | --- | --- | --- | --- | --- |
| `ab` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `abb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `cb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `aacbb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `ccbbb` | pertenece | acepta | acepta | acepta | acepta | acepta |
| `ba` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `aab` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `bc` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `acab` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |
| `abc` | no pertenece | rechaza | rechaza | rechaza | rechaza | rechaza |

Las diez cadenas dieron lo esperado en la original y en la transformada: **sí** (salida completa en [evidencias/practica5/jflap_salida.txt](../../evidencias/practica5/jflap_salida.txt)).

Además, con el reconocedor de Earley se compararon **todas** las cadenas de longitud 0 a 8 sobre el alfabeto {a, b, c}: 9,841 cadenas, 95 del lenguaje, **0 diferencias** entre la original y la Forma Normal de Chomsky de este repositorio.

Con la variante que, como JFLAP, no conserva λ (`a_cnf(conservar_lambda=False)`), hay 1 diferencia(s): la cadena vacía.

### CYK Parse y árbol de derivación de `aacbb`

JFLAP responde que `aacbb` se acepta. Esta es la tabla del algoritmo CYK calculada por `Gramatica.cyk` sobre la Forma Normal de Chomsky de este repositorio (cada celda tiene las variables que derivan la subcadena de esa longitud que empieza en esa posición):

|  | i = 1 (`a`) | i = 2 (`a`) | i = 3 (`c`) | i = 4 (`b`) | i = 5 (`b`) |
| --- | --- | --- | --- | --- | --- |
| longitud 5 | {E, S} |  |  |  |  |
| longitud 4 | {} | {E, I, S} |  |  |  |
| longitud 3 | {} | {E, S} | {B, E, I, S} |  |  |
| longitud 2 | {} | {} | {B, E, I, S} | {B, E, I, S} |  |
| longitud 1 | {F} | {F} | {A, B, E, H, S} | {B, E, G, S} | {B, E, G, S} |

S ∈ celda de longitud 5: **sí**. Árbol de derivación (una fila por nodo; las hojas son los terminales de la cadena):

```text
E
├── F
│   └── a
└── I
    ├── S
    │   ├── F
    │   │   └── a
    │   └── I
    │       ├── S
    │       │   └── c
    │       └── G
    │           └── b
    └── G
        └── b
```

El árbol tiene 9 nodos internos, que son los pasos de la derivación: 2·5 − 1 = 9, como debe ser en la Forma Normal de Chomsky.

### ¿Qué pasa con λ?

La gramática genera λ (S es anulable). Las formas normales de Chomsky y de Greibach no admiten producciones λ, así que hay dos maneras de tratar esa cadena, y las dos se probaron:

- **JFLAP la pierde.** Al quitar las producciones λ elimina la cadena vacía del lenguaje: la gramática transformada genera L(G) ∖ {λ}. Es lo que ocurre en las tres etapas de arriba. En la lista de comparación de Earley, la única diferencia entre la original y la de JFLAP es la cadena vacía.

- **La forma estándar la conserva con un inicial nuevo.** Se agrega `S' → S | λ`, donde S' no aparece en ningún lado derecho; así λ solo se deriva en un paso, al principio, y no vuelve a aparecer. `Gramatica.quitar_lambda(conservar_lambda=True)` y `a_cnf()` (que es lo que usa este repositorio por omisión) hacen eso:

```text
E → λ | FI | FG | AB | HA | c | BG | b
S → FI | FG | AB | HA | c | BG | b
```

La Forma Normal de Chomsky resultante acepta λ: **sí**, y es la que se guardó en `gramaticas/propia_cnf.jff`. Con λ, la definición de Forma Normal de Chomsky permite exactamente esa producción `S' → λ` mientras S' no aparezca a la derecha (Sipser, 2012, teorema 2.9).

## Conclusiones del Ejercicio 1

- Las tres gramáticas pasan a la Forma Normal de Chomsky con las cuatro etapas de JFLAP en el orden λ → unitarias → inútiles → Chomsky; el orden importa porque quitar λ puede crear unitarias y quitar unitarias puede dejar símbolos inútiles.
- Quitar producciones λ **cambia el lenguaje** si la gramática genera λ: JFLAP pierde esa cadena; para conservarla hay que agregar un inicial nuevo `S' → S | λ`.
- Las formas normales no son únicas: JFLAP y este repositorio obtienen gramáticas distintas (otros nombres, otro reparto al binarizar) que generan el mismo lenguaje, comprobado sobre todas las cadenas hasta longitud 8.
- El *Brute Force Parse* de JFLAP puede tardar mucho con cadenas largas y gramáticas transformadas (hubo que darle un tope de tiempo en el script); el *CYK Parse* siempre contesta en tiempo cúbico en la longitud de la cadena.
