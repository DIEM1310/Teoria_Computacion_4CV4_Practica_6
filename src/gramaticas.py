"""Gramáticas independientes del contexto y sus formas normales (Práctica 5, Ejercicios 1 y 2).

Python puro, sin Flet. Convenciones (las de JFLAP):

* Todos los símbolos son de un carácter. Una MAYÚSCULA es una variable; cualquier otro carácter es un
  terminal. El lado derecho de una producción es una cadena y la cadena vacía es λ.
* El símbolo inicial es el lado izquierdo de la primera producción del archivo.
* Cada transformación devuelve una gramática nueva; la original no se modifica.

Qué hay aquí: reconocedor de Earley (sirve de referencia independiente de las formas normales),
eliminación de producciones λ, de producciones unitarias y de símbolos inútiles, Forma Normal de
Chomsky, análisis CYK con árbol de derivación, Forma Normal de Greibach (por el método de eliminar
la recursividad izquierda), Forma de Backus-Naur y lectura y escritura de gramáticas en .jff.
"""

import itertools
import string
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from xml.sax.saxutils import escape

LAMBDA = "λ"
FLECHA = "→"
_VARIABLES = string.ascii_uppercase


class ErrorDeGramatica(ValueError):
    """La gramática o el texto de una gramática no son válidos."""


def es_variable(simbolo):
    return len(simbolo) == 1 and simbolo.isupper()


def _sin_repetidos(lista):
    visto, salida = set(), []
    for x in lista:
        if x not in visto:
            visto.add(x)
            salida.append(x)
    return salida


@dataclass
class Arbol:
    """Nodo de un árbol de derivación: una variable con sus hijos (otro Arbol o un terminal)."""
    simbolo: str
    hijos: tuple = ()

    def hoja(self):
        return not self.hijos

    def palabra(self):
        return "".join(h.palabra() if isinstance(h, Arbol) else h for h in self.hijos)

    def en_texto(self, prefijo="", ultimo=True, raiz=True):
        """Dibujo del árbol con caracteres de línea, una fila por nodo."""
        if raiz:
            filas = [self.simbolo]
            sangria = ""
        else:
            filas = [prefijo + ("└── " if ultimo else "├── ") + self.simbolo]
            sangria = prefijo + ("    " if ultimo else "│   ")
        for i, h in enumerate(self.hijos):
            final = i == len(self.hijos) - 1
            if isinstance(h, Arbol):
                filas.extend(h.en_texto(sangria, final, False))
            else:
                filas.append(sangria + ("└── " if final else "├── ") + h)
        return filas if not raiz else "\n".join(filas)


class Gramatica:
    """Gramática independiente del contexto. `reglas` es {variable: [lado derecho, ...]}."""

    def __init__(self, reglas, inicial="S", nombre="", reservadas=()):
        # reservadas: nombres de variables que alguna gramática anterior de la cadena de
        # transformaciones ya usó; las variables nuevas los evitan para no confundir al lector.
        self.reservadas = set(reservadas)
        self.reglas = {}
        for v, rs in reglas.items():
            if not es_variable(v):
                raise ErrorDeGramatica(f"«{v}» no es una variable (una mayúscula)")
            self.reglas[v] = _sin_repetidos(list(rs))
        if inicial not in self.reglas:
            raise ErrorDeGramatica(f"el símbolo inicial «{inicial}» no tiene producciones")
        self.inicial = inicial
        self.nombre = nombre
        for rs in self.reglas.values():
            for r in rs:
                for s in r:
                    if es_variable(s) and s not in self.reglas:
                        self.reglas[s] = []
        self._anulables = None

    # ------------------------------------------------------------------ construcción y texto
    @classmethod
    def desde_texto(cls, texto, nombre=""):
        """'S -> aAbB\\nA -> aA | a | λ'. Acepta -> o →; λ, ε, ^ o nada para la cadena vacía."""
        reglas, inicial = {}, None
        for linea in texto.strip().splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            partes = re.split(r"->|→", linea, maxsplit=1)
            if len(partes) != 2:
                raise ErrorDeGramatica(f"línea sin flecha: «{linea}»")
            izquierdo = partes[0].strip()
            if not es_variable(izquierdo):
                raise ErrorDeGramatica(f"el lado izquierdo «{izquierdo}» debe ser una variable")
            inicial = inicial or izquierdo
            for alternativa in partes[1].split("|"):
                alternativa = alternativa.strip().replace(" ", "")
                if alternativa in (LAMBDA, "ε", "^"):
                    alternativa = ""
                reglas.setdefault(izquierdo, []).append(alternativa)
        if inicial is None:
            raise ErrorDeGramatica("la gramática no tiene producciones")
        return cls(reglas, inicial, nombre)

    def __str__(self):
        return "\n".join(self.lineas())

    def lineas(self):
        """Una línea por variable, el inicial primero: 'S → aAbB | λ'."""
        salida = []
        for v in self.orden():
            alternativas = [r if r else LAMBDA for r in self.reglas[v]]
            salida.append(f"{v} {FLECHA} {' | '.join(alternativas) if alternativas else '∅'}")
        return salida

    def orden(self):
        """Variables con el inicial primero y el resto en el orden en que se declararon."""
        return [self.inicial] + [v for v in self.reglas if v != self.inicial]

    def producciones(self):
        return [(v, r) for v in self.orden() for r in self.reglas[v]]

    def numero_de_producciones(self):
        return sum(len(rs) for rs in self.reglas.values())

    def variables(self):
        return set(self.reglas)

    def terminales(self):
        return sorted({s for rs in self.reglas.values() for r in rs for s in r if not es_variable(s)})

    def igual_a(self, otra):
        """Mismas producciones y mismo inicial (sin importar el orden)."""
        return (self.inicial == otra.inicial
                and {v: set(rs) for v, rs in self.reglas.items()} == {v: set(rs) for v, rs in otra.reglas.items()})

    # ------------------------------------------------------------------ análisis
    def anulables(self):
        """Variables que derivan λ."""
        if self._anulables is None:
            an, cambio = set(), True
            while cambio:
                cambio = False
                for v, rs in self.reglas.items():
                    if v not in an and any(all(s in an for s in r) for r in rs):
                        an.add(v)
                        cambio = True
            self._anulables = an
        return self._anulables

    def genera_lambda(self):
        return self.inicial in self.anulables()

    def productivas(self):
        """Variables que derivan alguna cadena de terminales."""
        prod, cambio = set(), True
        while cambio:
            cambio = False
            for v, rs in self.reglas.items():
                if v not in prod and any(all(not es_variable(s) or s in prod for s in r) for r in rs):
                    prod.add(v)
                    cambio = True
        return prod

    def alcanzables(self):
        """Variables que aparecen en alguna forma sentencial derivable desde el inicial."""
        alc, pendientes = {self.inicial}, [self.inicial]
        while pendientes:
            for r in self.reglas[pendientes.pop()]:
                for s in r:
                    if es_variable(s) and s not in alc:
                        alc.add(s)
                        pendientes.append(s)
        return alc

    def unitarias(self):
        return [(v, r) for v, r in self.producciones() if len(r) == 1 and es_variable(r[0])]

    def tiene_lambda(self):
        return any("" in rs for rs in self.reglas.values())

    # ------------------------------------------------------------------ reconocedor de Earley
    def acepta(self, w):
        """Pertenencia por el algoritmo de Earley: no depende de ninguna forma normal, así que sirve
        para comprobar que una transformación conserva el lenguaje."""
        n = len(w)
        an = self.anulables()
        tabla = [set() for _ in range(n + 1)]
        for k in range(len(self.reglas[self.inicial])):
            tabla[0].add((self.inicial, k, 0, 0))
        for i in range(n + 1):
            cola = list(tabla[i])
            while cola:
                v, k, punto, origen = cola.pop()
                lado = self.reglas[v][k]
                if punto < len(lado):
                    s = lado[punto]
                    if es_variable(s):
                        for k2 in range(len(self.reglas[s])):
                            item = (s, k2, 0, i)
                            if item not in tabla[i]:
                                tabla[i].add(item)
                                cola.append(item)
                        if s in an:
                            item = (v, k, punto + 1, origen)
                            if item not in tabla[i]:
                                tabla[i].add(item)
                                cola.append(item)
                    elif i < n and w[i] == s:
                        tabla[i + 1].add((v, k, punto + 1, origen))
                else:
                    for (v2, k2, p2, o2) in list(tabla[origen]):
                        lado2 = self.reglas[v2][k2]
                        if p2 < len(lado2) and lado2[p2] == v:
                            item = (v2, k2, p2 + 1, o2)
                            if item not in tabla[i]:
                                tabla[i].add(item)
                                cola.append(item)
        return any(v == self.inicial and p == len(self.reglas[v][k]) and o == 0
                   for (v, k, p, o) in tabla[n])

    def lenguaje(self, largo):
        """Cadenas de longitud <= largo que genera (filtrando todas las cadenas del alfabeto)."""
        sigma = self.terminales()
        return {"".join(t) for n in range(largo + 1) for t in itertools.product(sigma, repeat=n) if self.acepta(t)}

    # ------------------------------------------------------------------ nombres nuevos
    def _derivada(self, reglas, inicial):
        """Gramática que resulta de transformar esta (conserva el nombre y los nombres ya usados)."""
        return Gramatica(reglas, inicial, self.nombre, self.reservadas | set(self.reglas))

    def _variable_nueva(self, preferida=None, usadas=()):
        usadas = set(self.reglas) | self.reservadas | set(usadas)
        if preferida and preferida not in usadas:
            return preferida
        for c in _VARIABLES:
            if c not in usadas:
                return c
        raise ErrorDeGramatica("se acabaron las letras mayúsculas para nombrar variables nuevas")

    # ------------------------------------------------------------------ Ejercicio 1: limpieza
    def quitar_lambda(self, conservar_lambda=False):
        """Elimina las producciones λ.

        Para cada producción se agregan todas las variantes que resultan de omitir variables
        anulables. Si el inicial es anulable, λ deja de estar en el lenguaje (es lo que hace JFLAP)
        salvo que conservar_lambda sea True: entonces se agrega un inicial nuevo S' → S | λ, que no
        aparece en ningún lado derecho (así λ solo se puede derivar al principio).
        """
        an = self.anulables()
        nuevas = {}
        for v, rs in self.reglas.items():
            salida = []
            for r in rs:
                opciones = [((s,), ()) if s in an else ((s,),) for s in r]
                for combinacion in itertools.product(*opciones):
                    candidata = "".join(x for parte in combinacion for x in parte)
                    if candidata:
                        salida.append(candidata)
            nuevas[v] = _sin_repetidos(salida)
        inicial = self.inicial
        if conservar_lambda and self.genera_lambda():
            nuevo = self._variable_nueva("S" if "S" not in self.reglas else None)
            nuevas = {nuevo: [inicial, ""], **nuevas}
            inicial = nuevo
        return self._derivada(nuevas, inicial)

    def cierre_unitario(self):
        """{A: variables B tales que A ⇒* B usando solo producciones unitarias} (sin incluir A)."""
        cierre = {}
        for v in self.reglas:
            alc, pendientes = [], [v]
            while pendientes:
                x = pendientes.pop(0)
                for r in self.reglas[x]:
                    if len(r) == 1 and es_variable(r[0]) and r[0] != v and r[0] not in alc:
                        alc.append(r[0])
                        pendientes.append(r[0])
            cierre[v] = alc
        return cierre

    def quitar_unitarias(self):
        """Elimina A → B: A hereda toda producción no unitaria de cada B al que llega por unitarias."""
        cierre = self.cierre_unitario()
        nuevas = {}
        for v in self.reglas:
            salida = []
            for b in [v] + cierre[v]:
                for r in self.reglas[b]:
                    if not (len(r) == 1 and es_variable(r[0])):
                        salida.append(r)
            nuevas[v] = _sin_repetidos(salida)
        return self._derivada(nuevas, self.inicial)

    def simbolos_inutiles(self):
        """(no productivas, inalcanzables): primero se quitan las no productivas y después, en la
        gramática que queda, las que no se alcanzan desde el inicial. Ese orden es el que importa."""
        no_productivas = [v for v in self.reglas if v not in self.productivas()]
        sin_no_productivas = self._sin_no_productivas()
        inalcanzables = [v for v in sin_no_productivas.reglas if v not in sin_no_productivas.alcanzables()]
        return no_productivas, inalcanzables

    def _sin_no_productivas(self):
        prod = self.productivas()
        if self.inicial not in prod:
            return self._derivada({self.inicial: []}, self.inicial)
        nuevas = {v: [r for r in rs if all(not es_variable(s) or s in prod for s in r)]
                  for v, rs in self.reglas.items() if v in prod}
        return self._derivada(nuevas, self.inicial)

    def quitar_inutiles(self):
        g = self._sin_no_productivas()
        alc = g.alcanzables()
        return self._derivada({v: rs for v, rs in g.reglas.items() if v in alc}, g.inicial)

    # ------------------------------------------------------------------ Ejercicio 1: Chomsky
    def terminales_a_variables(self):
        """Paso de Chomsky 1: en los lados derechos de longitud >= 2, cada terminal t pasa a una
        variable T con la producción T → t."""
        nuevas = {v: [] for v in self.reglas}
        auxiliar, adicionales = {}, {}
        for v, rs in self.reglas.items():
            for r in rs:
                if len(r) >= 2:
                    partes = []
                    for s in r:
                        if es_variable(s):
                            partes.append(s)
                            continue
                        if s not in auxiliar:
                            existente = next((x for x, rr in self.reglas.items() if rr == [s]), None)
                            auxiliar[s] = existente or self._variable_nueva(
                                s.upper() if es_variable(s.upper()) else None, usadas=adicionales)
                            if existente is None:
                                adicionales[auxiliar[s]] = [s]
                        partes.append(auxiliar[s])
                    r = "".join(partes)
                nuevas[v].append(r)
        nuevas.update(adicionales)
        return self._derivada(nuevas, self.inicial)

    def binarizar(self):
        """Paso de Chomsky 2: A → B1 B2 ... Bk (k > 2) pasa a A → B1 C1, C1 → B2 C2, ... con variables nuevas."""
        nuevas = {v: [] for v in self.reglas}
        adicionales, sufijos = {}, {}

        def nombre_de(sufijo):
            """Variable que deriva el sufijo (de al menos dos variables); se crea la primera vez que se pide."""
            if sufijo not in sufijos:
                derecho = sufijo if len(sufijo) == 2 else sufijo[0] + nombre_de(sufijo[1:])
                nombre = self._variable_nueva(usadas=adicionales)
                sufijos[sufijo] = nombre
                adicionales[nombre] = [derecho]
            return sufijos[sufijo]

        for v, rs in self.reglas.items():
            for r in rs:
                nuevas[v].append(r[0] + nombre_de(r[1:]) if len(r) > 2 else r)
        nuevas.update(adicionales)
        return self._derivada(nuevas, self.inicial)

    def es_cnf(self):
        """Toda producción es A → BC (dos variables) o A → a (un terminal); S → λ solo si S no aparece a la derecha."""
        for v, rs in self.reglas.items():
            for r in rs:
                if r == "":
                    if v != self.inicial or any(self.inicial in x for xs in self.reglas.values() for x in xs):
                        return False
                elif not ((len(r) == 1 and not es_variable(r)) or (len(r) == 2 and all(es_variable(s) for s in r))):
                    return False
        return True

    def a_cnf(self, conservar_lambda=True):
        """Forma Normal de Chomsky con las etapas (las de Transform Grammar de JFLAP, en su orden).

        Devuelve (pasos, gramática). pasos es una lista de (título, gramática después del paso);
        solo aparecen los pasos que cambiaron algo.
        """
        pasos = [("Gramática original", self)]
        actual = self

        def aplicar(titulo, f):
            nonlocal actual
            nueva = f(actual)
            if not nueva.igual_a(actual):
                pasos.append((titulo, nueva))
            actual = nueva
        aplicar("Eliminación de producciones λ", lambda g: g.quitar_lambda(conservar_lambda))
        aplicar("Eliminación de producciones unitarias", lambda g: g.quitar_unitarias())
        aplicar("Eliminación de símbolos inútiles", lambda g: g.quitar_inutiles())
        aplicar("Terminales a variables", lambda g: g.terminales_a_variables())
        aplicar("Lados derechos de longitud mayor que 2", lambda g: g.binarizar())
        return pasos, actual

    # ------------------------------------------------------------------ CYK
    def cyk(self, w):
        """Algoritmo CYK (la gramática debe estar en Forma Normal de Chomsky).

        Devuelve (tabla, acepta, árbol). tabla[(i, j)] es el conjunto de variables que derivan
        w[i:j] (j exclusivo); árbol es un árbol de derivación de w o None.
        """
        if not self.es_cnf():
            raise ErrorDeGramatica("CYK necesita una gramática en Forma Normal de Chomsky")
        n = len(w)
        if n == 0:
            acepta = "" in self.reglas[self.inicial]
            return {}, acepta, Arbol(self.inicial, ()) if acepta else None
        tabla, como = {}, {}
        for i, a in enumerate(w):
            tabla[(i, i + 1)] = {v for v, rs in self.reglas.items() if a in rs}
            for v in tabla[(i, i + 1)]:
                como[(i, i + 1, v)] = a
        for largo in range(2, n + 1):
            for i in range(0, n - largo + 1):
                j = i + largo
                celda = set()
                for k in range(i + 1, j):
                    for v, rs in self.reglas.items():
                        for r in rs:
                            if len(r) == 2 and r[0] in tabla[(i, k)] and r[1] in tabla[(k, j)]:
                                if v not in celda:
                                    como[(i, j, v)] = (k, r[0], r[1])
                                celda.add(v)
                tabla[(i, j)] = celda
        acepta = self.inicial in tabla[(0, n)]

        def construir(i, j, v):
            c = como[(i, j, v)]
            if isinstance(c, str):
                return Arbol(v, (c,))
            k, b, d = c
            return Arbol(v, (construir(i, k, b), construir(k, j, d)))
        return tabla, acepta, construir(0, n, self.inicial) if acepta else None

    # ------------------------------------------------------------------ Ejercicio 2: Greibach
    def es_gnf(self):
        """Toda producción es A → a α con a terminal y α una cadena de variables (S → λ solo si S no aparece a la derecha)."""
        for v, rs in self.reglas.items():
            for r in rs:
                if r == "":
                    if v != self.inicial or any(self.inicial in x for xs in self.reglas.values() for x in xs):
                        return False
                elif es_variable(r[0]) or not all(es_variable(s) for s in r[1:]):
                    return False
        return True

    def a_gnf(self, conservar_lambda=True):
        """Forma Normal de Greibach por eliminación de recursividad izquierda (método de Paull).

        Devuelve (pasos, gramática); pasos es una lista de (título, gramática, detalle) con cada etapa:

        1. Quitar producciones λ, unitarias e inútiles.
        2. Numerar las variables A1, ..., An. Para i = 1..n: sustituir en Ai → Aj γ (j < i) las
           producciones de Aj, y eliminar la recursividad izquierda inmediata Ai → Ai α | β
           con una variable nueva Zi: Ai → β | β Zi, Zi → α | α Zi.
           Al terminar, toda producción de Ai empieza con un terminal o con Aj, j > i.
        3. De An hacia A1, sustituir Ai → Aj γ (j > i): ya empiezan con terminal.
        4. Sustituir las Zi → Aj γ de la misma manera.
        5. Cada terminal que no está en la primera posición pasa a una variable T → t.
        """
        pasos = []
        base, limpia = [("Gramática original", self, "")], self
        for titulo, f in (("Eliminación de producciones λ", lambda g: g.quitar_lambda(False)),
                          ("Eliminación de producciones unitarias", lambda g: g.quitar_unitarias()),
                          ("Eliminación de símbolos inútiles", lambda g: g.quitar_inutiles())):
            nueva = f(limpia)
            if not nueva.igual_a(limpia):
                base.append((titulo, nueva, ""))
            limpia = nueva
        pasos.extend(base)
        lambda_en_lenguaje = self.genera_lambda()
        orden = [v for v in limpia.orden() if limpia.reglas[v]]
        reglas = {v: list(limpia.reglas[v]) for v in orden}
        usadas = set(limpia.reglas) | limpia.reservadas | set(self.reglas)
        indice = {v: i for i, v in enumerate(orden)}
        zetas = []

        def nueva_variable(preferida):
            for c in ([preferida] if preferida else []) + list(_VARIABLES):
                if c not in usadas:
                    usadas.add(c)
                    return c
            raise ErrorDeGramatica("se acabaron las letras mayúsculas para nombrar variables nuevas")

        def instantanea(titulo, detalle=""):
            copia = {v: list(rs) for v, rs in reglas.items()}
            pasos.append((titulo, self._derivada(copia, limpia.inicial), detalle))

        # --- etapa 2: orden creciente
        for i, ai in enumerate(orden):
            notas = []
            for aj in orden[:i]:
                nuevas = []
                for r in reglas[ai]:
                    if r and r[0] == aj:
                        nuevas.extend(delta + r[1:] for delta in reglas[aj])
                        notas.append(f"{ai} → {r if r else LAMBDA}: se sustituye {aj}")
                    else:
                        nuevas.append(r)
                reglas[ai] = _sin_repetidos(nuevas)
            recursivas = [r[1:] for r in reglas[ai] if r and r[0] == ai]
            if recursivas:
                z = nueva_variable(None)
                zetas.append(z)
                otras = [r for r in reglas[ai] if not (r and r[0] == ai)]
                reglas[ai] = _sin_repetidos(otras + [b + z for b in otras])
                reglas[z] = _sin_repetidos(recursivas + [a + z for a in recursivas])
                notas.append(f"recursividad izquierda en {ai}: variable nueva {z}")
            instantanea(f"Etapa 2, variable {ai} (A{i + 1})", "; ".join(notas) if notas else "sin cambios")
        # --- etapa 3: orden decreciente
        for i in range(len(orden) - 1, -1, -1):
            ai = orden[i]
            nuevas = []
            for r in reglas[ai]:
                if r and es_variable(r[0]) and r[0] in indice:
                    nuevas.extend(delta + r[1:] for delta in reglas[r[0]])
                else:
                    nuevas.append(r)
            reglas[ai] = _sin_repetidos(nuevas)
        instantanea("Etapa 3: sustituciones de An a A1")
        # --- etapa 4: las variables Z
        for z in zetas:
            nuevas = []
            for r in reglas[z]:
                if r and es_variable(r[0]) and r[0] in indice:
                    nuevas.extend(delta + r[1:] for delta in reglas[r[0]])
                else:
                    nuevas.append(r)
            reglas[z] = _sin_repetidos(nuevas)
        if zetas:
            instantanea("Etapa 4: sustituciones en " + ", ".join(zetas))
        # --- etapa 5: terminales que no van al principio
        auxiliar = {}
        for v in list(reglas):
            for k, r in enumerate(reglas[v]):
                if len(r) > 1 and any(not es_variable(s) for s in r[1:]):
                    nuevo = r[0]
                    for s in r[1:]:
                        if es_variable(s):
                            nuevo += s
                        else:
                            if s not in auxiliar:
                                existente = next((x for x, rr in reglas.items() if rr == [s]), None)
                                auxiliar[s] = existente or nueva_variable(s.upper() if es_variable(s.upper()) else None)
                                if existente is None:
                                    reglas[auxiliar[s]] = [s]
                            nuevo += auxiliar[s]
                    reglas[v][k] = nuevo
        if auxiliar:
            instantanea("Etapa 5: terminales en posiciones que no son la primera")
        final = self._derivada(reglas, limpia.inicial)
        if lambda_en_lenguaje and conservar_lambda:
            inicial = nueva_variable("S" if "S" not in usadas else None)
            reglas2 = {inicial: [r for r in final.reglas[final.inicial]] + [""], **final.reglas}
            final = self._derivada(reglas2, inicial)
            pasos.append(("λ ∈ L(G): inicial nuevo con S' → λ", final, ""))
        # Las variables que ya no se alcanzan (por ejemplo, tras las sustituciones) se descartan.
        if not final.es_gnf():
            raise ErrorDeGramatica("no se obtuvo la Forma Normal de Greibach")
        podada = final.quitar_inutiles()
        if not podada.igual_a(final):
            pasos.append(("Eliminación de variables que ya no se alcanzan", podada, ""))
            final = podada
        return pasos, final

    # ------------------------------------------------------------------ Forma de Backus-Naur
    def a_bnf(self):
        """La gramática en BNF: <V> ::= "t" <W> | ... ; la cadena vacía se escribe «""»."""
        def alternativa(r):
            if not r:
                return '""'
            return " ".join(f"<{s}>" if es_variable(s) else f'"{s}"' for s in r)
        return "\n".join(f"<{v}> ::= " + " | ".join(alternativa(r) for r in self.reglas[v])
                         for v in self.orden() if self.reglas[v])

    # ------------------------------------------------------------------ .jff
    def a_jff(self):
        """Texto .jff de JFLAP 7.1 (la primera producción es la del símbolo inicial)."""
        filas = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with JFLAP 7.1.-->'
                 "<structure>", "\t<type>grammar</type>", "\t<!--The list of productions.-->"]
        for v, r in self.producciones():
            derecho = f"<right>{escape(r)}</right>" if r else "<right/>"
            filas.append(f"\t<production>\n\t\t<left>{escape(v)}</left>\n\t\t{derecho}\n\t</production>")
        filas.append("</structure>")
        return "\n".join(filas) + "\n"

    @classmethod
    def desde_jff(cls, contenido, nombre=""):
        try:
            raiz = ET.fromstring(contenido)
        except ET.ParseError as e:
            raise ErrorDeGramatica(f"el .jff no es XML válido: {e}") from e
        if (raiz.findtext("type") or "").strip() != "grammar":
            raise ErrorDeGramatica("el .jff no es una gramática")
        reglas, inicial = {}, None
        for p in raiz.findall("production"):
            izquierdo = (p.findtext("left") or "").strip()
            derecho = (p.findtext("right") or "").strip()
            if not es_variable(izquierdo):
                raise ErrorDeGramatica(f"el lado izquierdo «{izquierdo}» debe ser una variable")
            inicial = inicial or izquierdo
            reglas.setdefault(izquierdo, []).append(derecho)
        if inicial is None:
            raise ErrorDeGramatica("la gramática no tiene producciones")
        return cls(reglas, inicial, nombre)

    def guardar_jff(self, ruta):
        with open(ruta, "w", encoding="utf-8", newline="\n") as f:
            f.write(self.a_jff())

    @classmethod
    def leer_jff(cls, ruta):
        with open(ruta, encoding="utf-8") as f:
            return cls.desde_jff(f.read(), nombre=str(ruta))


# ---------------------------------------------------------------------------
# Comparación de dos gramáticas por cadenas
# ---------------------------------------------------------------------------

def cadenas_hasta(sigma, largo):
    for n in range(largo + 1):
        for t in itertools.product(sigma, repeat=n):
            yield "".join(t)


def comparar(g1, g2, largo, sigma=None):
    """Compara g1 y g2 con Earley sobre todas las cadenas de longitud <= largo.
    Devuelve (cuántas cadenas se probaron, cuántas están en el lenguaje, lista de discrepancias)."""
    sigma = sigma or sorted(set(g1.terminales()) | set(g2.terminales()))
    probadas = dentro = 0
    diferencias = []
    for w in cadenas_hasta(sigma, largo):
        a, b = g1.acepta(w), g2.acepta(w)
        probadas += 1
        dentro += a
        if a != b:
            diferencias.append(w)
    return probadas, dentro, diferencias
