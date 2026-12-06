# Descripciones instantáneas (ejercicios 352 a 356 de la Lista 5)

Una **descripción instantánea** (configuración) es la terna (estado, entrada pendiente, contenido de la pila). `⊢` es «pasa en un paso a». La pila se escribe con el tope a la derecha (como el Anexo 1 del enunciado) y λ es la entrada o la pila vacía. Todas las cadenas se simularon también en JFLAP con el mismo resultado.

## Ejercicio 352

Descripciones instantáneas del autómata del ejercicio 345 con ω = 00111.

**Resultado:** ω = `00111` **se rechaza** (criterio: por estado final). El autómata tiene 2 recorridos distintos; ninguno acepta.

**Recorrido 1: no acepta**

```text
(q0, 00111, Z) ⊢ (q0, 0111, ZX) ⊢ (q0, 111, ZXX) ⊢ (q1, 11, ZX) ⊢ (q1, 1, Z) ⊢ (qf, 1, Z)
```

**Recorrido 2: no acepta**

```text
(q0, 00111, Z) ⊢ (qf, 00111, Z)
```

Recorrido que más entrada consume (el primero de la lista), con la operación de cada paso:

```text
Estado  Entrada pendiente  Pila  Operación
q0      00111              Z     configuración inicial
q0      0111               ZX    push(X) al leer 0
q0      111                ZXX   push(X) al leer 0
q1      11                 ZX    pop(X) al leer 1
q1      1                  Z     pop(X) al leer 1
qf      1                  Z     nop (transición λ)
```

## Ejercicio 353

Descripciones instantáneas del autómata del ejercicio 346 con ω = aabbcc.

**Resultado:** ω = `aabbcc` **se acepta** (criterio: por estado final). El autómata tiene 8 recorridos distintos; 2 aceptan.

**Recorrido 1: ACEPTA**

```text
(q0, aabbcc, Z) ⊢ (q1, aabbcc, Z) ⊢ (q1, abbcc, ZX) ⊢ (q1, bbcc, ZXX) ⊢ (q2, bbcc, ZXX) ⊢ (q2, bcc, ZX) ⊢ (q2, cc, Z) ⊢ (q3, cc, Z) ⊢ (q3, c, Z) ⊢ (q3, λ, Z)
```

**Recorrido 2: ACEPTA**

```text
(q0, aabbcc, Z) ⊢ (q4, aabbcc, Z) ⊢ (q4, abbcc, Z) ⊢ (q4, bbcc, Z) ⊢ (q5, bbcc, Z) ⊢ (q5, bcc, ZX) ⊢ (q5, cc, ZXX) ⊢ (q6, cc, ZXX) ⊢ (q6, c, ZX) ⊢ (q6, λ, Z) ⊢ (q7, λ, Z)
```

**Recorrido 3: no acepta**

```text
(q0, aabbcc, Z) ⊢ (q4, aabbcc, Z) ⊢ (q4, abbcc, Z) ⊢ (q4, bbcc, Z) ⊢ (q5, bbcc, Z) ⊢ (q5, bcc, ZX) ⊢ (q6, bcc, ZX)
```

**Recorrido 4: no acepta**

```text
(q0, aabbcc, Z) ⊢ (q4, aabbcc, Z) ⊢ (q4, abbcc, Z) ⊢ (q4, bbcc, Z) ⊢ (q5, bbcc, Z) ⊢ (q6, bbcc, Z) ⊢ (q7, bbcc, Z)
```

**Recorrido 5: no acepta**

```text
(q0, aabbcc, Z) ⊢ (q4, aabbcc, Z) ⊢ (q4, abbcc, Z) ⊢ (q5, abbcc, Z) ⊢ (q6, abbcc, Z) ⊢ (q7, abbcc, Z)
```

**Recorrido 6: no acepta**

```text
(q0, aabbcc, Z) ⊢ (q1, aabbcc, Z) ⊢ (q1, abbcc, ZX) ⊢ (q2, abbcc, ZX)
```

**Recorrido 7: no acepta**

```text
(q0, aabbcc, Z) ⊢ (q4, aabbcc, Z) ⊢ (q5, aabbcc, Z) ⊢ (q6, aabbcc, Z) ⊢ (q7, aabbcc, Z)
```

**Recorrido 8: no acepta**

```text
(q0, aabbcc, Z) ⊢ (q1, aabbcc, Z) ⊢ (q2, aabbcc, Z) ⊢ (q3, aabbcc, Z)
```

Recorrido que acepta (el primero de la lista), con la operación de cada paso:

```text
Estado  Entrada pendiente  Pila  Operación
q0      aabbcc             Z     configuración inicial
q1      aabbcc             Z     nop (transición λ)
q1      abbcc              ZX    push(X) al leer a
q1      bbcc               ZXX   push(X) al leer a
q2      bbcc               ZXX   nop (transición λ)
q2      bcc                ZX    pop(X) al leer b
q2      cc                 Z     pop(X) al leer b
q3      cc                 Z     nop (transición λ)
q3      c                  Z     nop al leer c
q3      λ                  Z     nop al leer c
```

## Ejercicio 354

Descripciones instantáneas del autómata del ejercicio 346 con ω = aaabbc.

**Resultado:** ω = `aaabbc` **se rechaza** (criterio: por estado final). El autómata tiene 10 recorridos distintos; ninguno acepta.

**Recorrido 1: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q4, aabbc, Z) ⊢ (q4, abbc, Z) ⊢ (q4, bbc, Z) ⊢ (q5, bbc, Z) ⊢ (q5, bc, ZX) ⊢ (q5, c, ZXX) ⊢ (q6, c, ZXX) ⊢ (q6, λ, ZX)
```

**Recorrido 2: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q1, aaabbc, Z) ⊢ (q1, aabbc, ZX) ⊢ (q1, abbc, ZXX) ⊢ (q1, bbc, ZXXX) ⊢ (q2, bbc, ZXXX) ⊢ (q2, bc, ZXX) ⊢ (q2, c, ZX)
```

**Recorrido 3: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q4, aabbc, Z) ⊢ (q4, abbc, Z) ⊢ (q4, bbc, Z) ⊢ (q5, bbc, Z) ⊢ (q5, bc, ZX) ⊢ (q6, bc, ZX)
```

**Recorrido 4: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q4, aabbc, Z) ⊢ (q4, abbc, Z) ⊢ (q4, bbc, Z) ⊢ (q5, bbc, Z) ⊢ (q6, bbc, Z) ⊢ (q7, bbc, Z)
```

**Recorrido 5: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q4, aabbc, Z) ⊢ (q4, abbc, Z) ⊢ (q5, abbc, Z) ⊢ (q6, abbc, Z) ⊢ (q7, abbc, Z)
```

**Recorrido 6: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q1, aaabbc, Z) ⊢ (q1, aabbc, ZX) ⊢ (q1, abbc, ZXX) ⊢ (q2, abbc, ZXX)
```

**Recorrido 7: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q4, aabbc, Z) ⊢ (q5, aabbc, Z) ⊢ (q6, aabbc, Z) ⊢ (q7, aabbc, Z)
```

**Recorrido 8: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q1, aaabbc, Z) ⊢ (q1, aabbc, ZX) ⊢ (q2, aabbc, ZX)
```

**Recorrido 9: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q5, aaabbc, Z) ⊢ (q6, aaabbc, Z) ⊢ (q7, aaabbc, Z)
```

**Recorrido 10: no acepta**

```text
(q0, aaabbc, Z) ⊢ (q1, aaabbc, Z) ⊢ (q2, aaabbc, Z) ⊢ (q3, aaabbc, Z)
```

Recorrido que más entrada consume (el primero de la lista), con la operación de cada paso:

```text
Estado  Entrada pendiente  Pila  Operación
q0      aaabbc             Z     configuración inicial
q4      aaabbc             Z     nop (transición λ)
q4      aabbc              Z     nop al leer a
q4      abbc               Z     nop al leer a
q4      bbc                Z     nop al leer a
q5      bbc                Z     nop (transición λ)
q5      bc                 ZX    push(X) al leer b
q5      c                  ZXX   push(X) al leer b
q6      c                  ZXX   nop (transición λ)
q6      λ                  ZX    pop(X) al leer c
```

## Ejercicio 355

Diagrama del autómata P (Figura 1) y descripciones instantáneas con ω = 1011.

![Ej_355_figura_1 dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_355_figura_1.png)

Detalle de las transiciones y del autómata R por estado final en [01-automatas-de-pila-jflap.md](01-automatas-de-pila-jflap.md).

**Resultado:** ω = `1011` **se rechaza** (criterio: por pila vacía). El autómata tiene 1 recorrido distinto; ninguno acepta.

**Recorrido 1: no acepta**

```text
(A, 1011, Z) ⊢ (A, 011, 11) ⊢ (A, 11, 10) ⊢ (A, 1, 11) ⊢ (A, λ, 1)
```

Recorrido que más entrada consume (el primero de la lista), con la operación de cada paso:

```text
Estado  Entrada pendiente  Pila  Operación
A       1011               Z     configuración inicial
A       011                11    pop(Z), push(1), push(1) al leer 1
A       11                 10    pop(1), push(0) al leer 0
A       1                  11    pop(0), push(1) al leer 1
A       λ                  1     pop(1) al leer 1
```

## Ejercicio 356

Diagrama del autómata P (Figura 2) y descripciones instantáneas con ω = 0010001.

![Ej_356_figura_2 dibujado por JFLAP](../../evidencias/practica6/jflap/Ej_356_figura_2.png)

Detalle de las transiciones y del autómata R por estado final en [01-automatas-de-pila-jflap.md](01-automatas-de-pila-jflap.md).

**Resultado:** ω = `0010001` **se acepta** (criterio: por pila vacía). El autómata tiene 10 recorridos distintos; 1 acepta.

**Recorrido 1: ACEPTA**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (B, 001, 101) ⊢ (A, 01, 10) ⊢ (A, 1, 1) ⊢ (A, λ, λ)
```

**Recorrido 2: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (B, 001, 101) ⊢ (A, 01, 10) ⊢ (A, 1, 1) ⊢ (B, λ, 00)
```

**Recorrido 3: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (B, 001, 101) ⊢ (A, 01, 10) ⊢ (A, 1, 111) ⊢ (A, λ, 11)
```

**Recorrido 4: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (B, 001, 101) ⊢ (A, 01, 10) ⊢ (A, 1, 111) ⊢ (B, λ, 1100)
```

**Recorrido 5: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (A, 001, 1000) ⊢ (A, 01, 100) ⊢ (A, 1, 1011) ⊢ (A, λ, 101)
```

**Recorrido 6: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (A, 001, 1000) ⊢ (A, 01, 100) ⊢ (A, 1, 1011) ⊢ (B, λ, 10100)
```

**Recorrido 7: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (A, 001, 1000) ⊢ (A, 01, 10011) ⊢ (B, 1, 1001) ⊢ (B, λ, 10011)
```

**Recorrido 8: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (A, 001, 1000) ⊢ (A, 01, 100) ⊢ (A, 1, 10)
```

**Recorrido 9: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (A, 0001, 1) ⊢ (B, 001, λ)
```

**Recorrido 10: no acepta**

```text
(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, λ)
```

Recorrido que acepta (el primero de la lista), con la operación de cada paso:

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
