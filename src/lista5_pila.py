"""Autómatas de pila de la sección «Autómatas con Pila» de la Lista 5 (ejercicios 345 a 361) para la Práctica 6.

Cada ejercicio es un `EjercicioDePila`: el enunciado, el lenguaje, el criterio de aceptación que pide el
ejercicio, el autómata (se construye con `automata()`), un predicado que decide si una cadena pertenece al
lenguaje (independiente del autómata, para comprobarlo) y cadenas que sí y que no pertenecen.

Convenciones:

* La pila empieza con la «Z» de JFLAP (en la Lista 5 es α₀). Las transiciones se escriben como en JFLAP,
  `lee, retira / apila`, con la primera letra de `retira` y de `apila` en el tope (ver `pila.py`).
* Donde el enunciado dice «n ∈ ℕ» se toma ℕ = {0, 1, 2, …}: la cadena vacía pertenece al lenguaje (345, 351).
* El ejercicio 350 se interpreta como el lenguaje de las cadenas ω₁ω₂ con |ω₁| = |ω₂| y ω₁ ≠ ω₂ᴿ, sobre Σ = {0, 1}
  (los no palíndromos de longitud par). Sin exigir |ω₁| = |ω₂|, toda cadena no vacía estaría en el lenguaje
  (basta ω₁ = λ y ω₂ = ω), y el ejercicio sería trivial; se explica en la documentación.
* Los ejercicios 355 y 356 dan el diagrama de un autómata P que acepta por pila vacía; aquí se dibujan tal cual
  y se construye el autómata R equivalente que acepta por estado final (`pila_vacia_a_estado_final`).
"""

import re
from dataclasses import dataclass, field

from gramaticas import Gramatica, cadenas_hasta
from pila import (ESTADO_FINAL, PILA_VACIA, AutomataPila)


# ---------------------------------------------------------------------------
# Predicados: la definición del lenguaje, sin autómatas
# ---------------------------------------------------------------------------

def _abc(w):
    """(i, j, k) si w = aⁱbʲcᵏ, o None."""
    m = re.fullmatch(r"(a*)(b*)(c*)", w)
    return None if m is None else tuple(len(g) for g in m.groups())


def p345(w):
    n = len(w) // 2
    return len(w) % 2 == 0 and w == "0" * n + "1" * n


def p346(w):
    t = _abc(w)
    return t is not None and (t[0] == t[1] or t[1] == t[2])


def p347(w):
    return w.count("0") == 2 * w.count("1")


def p348(w):
    ceros = unos = 0
    for c in w:
        ceros, unos = ceros + (c == "0"), unos + (c == "1")
        if ceros < unos:
            return False
    return True


def p349(w):
    t = _abc(w)
    return t is not None and t[2] == t[0] + t[1]


def p350(w):
    n = len(w) // 2
    return len(w) % 2 == 0 and w[:n] != w[n:][::-1]


def p351(w):
    return any(w == "ab" + "ab" * n + "b" + "ba" * n for n in range(len(w)))


def p357(w):
    m = re.fullmatch(r"(a+)(b+)(a+)", w)
    return m is not None and len(m.group(1)) == len(m.group(3))


def p358(w):
    n = len(w) // 3
    return len(w) % 3 == 0 and n >= 1 and w == "a" * n + "b" * (2 * n)


def p359(w):
    m = re.fullmatch(r"(a+)(b+)(c+)", w)
    return m is not None and len(m.group(1)) == len(m.group(2))


def p361(w):
    m = re.fullmatch(r"(a*)(b*)", w)
    return m is not None and len(m.group(1)) > len(m.group(2))


# ---------------------------------------------------------------------------
# Autómatas
# ---------------------------------------------------------------------------

def _armar(nombre, alfabeto, pila, estados, finales, criterio, transiciones):
    """Autómata con estado inicial `estados[0]`, la Z de JFLAP como fondo y las transiciones dadas como
    (desde, lee, retira, hacia, apila)."""
    return AutomataPila(alfabeto, pila, estados, estados[0], finales, transiciones, "Z", criterio, nombre)


def pda345():
    # {0ⁿ1ⁿ}: por cada 0 se apila una X y por cada 1 se desapila; si queda solo la Z, se acepta.
    return _armar("Ej_345_0n1n", "01", "ZX", ["q0", "q1", "qf"], ["qf"], ESTADO_FINAL, [
        ("q0", "0", "Z", "q0", "XZ"), ("q0", "0", "X", "q0", "XX"),
        ("q0", "1", "X", "q1", ""), ("q1", "1", "X", "q1", ""),
        ("q0", "", "Z", "qf", "Z"), ("q1", "", "Z", "qf", "Z")])


def pda346():
    # {aⁱbʲcᵏ: i = j ó j = k}: al principio se adivina (λ) cuál de las dos igualdades se va a comprobar.
    return _armar("Ej_346_i_igual_j_o_j_igual_k", "abc", "ZX",
                  ["q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7"], ["q3", "q7"], ESTADO_FINAL, [
        ("q0", "", "Z", "q1", "Z"), ("q0", "", "Z", "q4", "Z"),
        # rama i = j: apilar las a, desapilar con las b y dejar pasar las c
        ("q1", "a", "Z", "q1", "XZ"), ("q1", "a", "X", "q1", "XX"), ("q1", "", "", "q2", ""),
        ("q2", "b", "X", "q2", ""), ("q2", "", "Z", "q3", "Z"), ("q3", "c", "Z", "q3", "Z"),
        # rama j = k: dejar pasar las a, apilar con las b y desapilar con las c
        ("q4", "a", "", "q4", ""), ("q4", "", "", "q5", ""),
        ("q5", "b", "Z", "q5", "XZ"), ("q5", "b", "X", "q5", "XX"), ("q5", "", "", "q6", ""),
        ("q6", "c", "X", "q6", ""), ("q6", "", "Z", "q7", "Z")])


def pda347():
    # El doble de ceros que de unos: la pila lleva v = #0 − 2·#1. A (sobran ceros) o B (faltan ceros) por unidad.
    # Un 1 resta 2: la primera unidad se resta al leer el 1 y la segunda, con una transición λ desde q1.
    return _armar("Ej_347_doble_de_ceros_que_de_unos", "01", "ZAB", ["q0", "q1", "qf"], ["qf"], ESTADO_FINAL, [
        ("q0", "0", "Z", "q0", "AZ"), ("q0", "0", "A", "q0", "AA"), ("q0", "0", "B", "q0", ""),
        ("q0", "1", "Z", "q1", "BZ"), ("q0", "1", "A", "q1", ""), ("q0", "1", "B", "q1", "BB"),
        ("q1", "", "Z", "q0", "BZ"), ("q1", "", "A", "q0", ""), ("q1", "", "B", "q0", "BB"),
        ("q0", "", "Z", "qf", "Z")])


def pda348():
    # Todo prefijo tiene al menos tantos ceros como unos: la pila cuenta los ceros que sobran; q0 es final.
    return _armar("Ej_348_prefijos_con_mas_ceros", "01", "ZX", ["q0"], ["q0"], ESTADO_FINAL, [
        ("q0", "0", "Z", "q0", "XZ"), ("q0", "0", "X", "q0", "XX"), ("q0", "1", "X", "q0", "")])


def pda349():
    # {aⁿbᵐcⁿ⁺ᵐ}: se apila una X por cada a y por cada b, y se desapila una por cada c.
    return _armar("Ej_349_an_bm_cnm", "abc", "ZX", ["q0", "q1", "q2", "qf"], ["qf"], ESTADO_FINAL, [
        ("q0", "a", "Z", "q0", "XZ"), ("q0", "a", "X", "q0", "XX"),
        ("q0", "b", "Z", "q1", "XZ"), ("q0", "b", "X", "q1", "XX"), ("q1", "b", "X", "q1", "XX"),
        ("q0", "c", "X", "q2", ""), ("q1", "c", "X", "q2", ""), ("q2", "c", "X", "q2", ""),
        ("q0", "", "Z", "qf", "Z"), ("q2", "", "Z", "qf", "Z")])


def pda350():
    # ω₁ω₂ con |ω₁| = |ω₂| y ω₁ ≠ ω₂ᴿ: se apila ω₁, se adivina (λ) la mitad, se compara con ω₂ hasta hallar una
    # diferencia (q1 → q2) y en q2 se sigue desapilando una por símbolo para que las longitudes coincidan.
    t = [("q0", x, y, "q0", x + y) for x in "01" for y in "01"]
    t += [("q0", x, "Z", "q0", x + "Z") for x in "01"]
    t += [("q0", "", "", "q1", "")]
    t += [("q1", x, x, "q1", "") for x in "01"]
    t += [("q1", "0", "1", "q2", ""), ("q1", "1", "0", "q2", "")]
    t += [("q2", x, y, "q2", "") for x in "01" for y in "01"]
    t += [("q2", "", "Z", "qf", "Z")]
    return _armar("Ej_350_w1_distinto_de_w2_inverso", "01", "Z01", ["q0", "q1", "q2", "qf"], ["qf"], ESTADO_FINAL, t)


def pda351():
    # ab (ab)ⁿ b (ba)ⁿ: se apila una X por cada «ab» del bloque (ab)ⁿ y se desapila una por cada «ba» final.
    return _armar("Ej_351_ab_abn_b_ban", "ab", "ZX", ["q0", "q1", "q2", "q3", "q4", "q5", "qf"], ["qf"], ESTADO_FINAL, [
        ("q0", "a", "", "q1", ""), ("q1", "b", "", "q2", ""),
        ("q2", "a", "", "q3", "X"), ("q3", "b", "", "q2", ""),
        ("q2", "b", "", "q4", ""), ("q4", "b", "X", "q5", ""), ("q5", "a", "", "q4", ""),
        ("q4", "", "Z", "qf", "Z")])


def pda355():
    # Figura 1 de la Lista 5: un solo estado; acepta por pila vacía.
    return _armar("Ej_355_figura_1", "01", "Z01", ["A"], [], PILA_VACIA, [
        ("A", "0", "Z", "A", "00"), ("A", "1", "Z", "A", "11"),
        ("A", "0", "0", "A", ""), ("A", "0", "1", "A", "0"),
        ("A", "1", "0", "A", "1"), ("A", "1", "1", "A", "")])


def pda356():
    # Figura 2 de la Lista 5: dos estados; acepta por pila vacía.
    return _armar("Ej_356_figura_2", "01", "Z01", ["A", "B"], [], PILA_VACIA, [
        ("A", "0", "Z", "A", "0"), ("A", "1", "Z", "A", "1"),
        ("A", "0", "0", "A", ""), ("A", "0", "0", "A", "11"), ("A", "1", "1", "A", ""),
        ("A", "1", "1", "B", "00"), ("A", "0", "1", "B", ""),
        ("B", "1", "1", "B", "11"), ("B", "0", "0", "B", "1"),
        ("B", "0", "0", "A", "00"), ("B", "0", "1", "A", "")])


def pda357():
    # {aⁿbᵐaⁿ: m, n ≥ 1} por pila vacía: se apila por cada a, se deja pasar las b y se desapila con las últimas a.
    return _armar("Ej_357_an_bm_an_pila_vacia", "ab", "ZX", ["q0", "q1", "q2", "q3"], [], PILA_VACIA, [
        ("q0", "a", "Z", "q0", "XZ"), ("q0", "a", "X", "q0", "XX"),
        ("q0", "b", "X", "q1", "X"), ("q1", "b", "X", "q1", "X"),
        ("q1", "a", "X", "q2", ""), ("q2", "a", "X", "q2", ""),
        ("q2", "", "Z", "q3", "")])


def pda358():
    # {aⁿb²ⁿ: n ≥ 1} por pila vacía: por cada a se apilan dos X y por cada b se desapila una.
    return _armar("Ej_358_an_b2n_pila_vacia", "ab", "ZX", ["q0", "q1", "q2"], [], PILA_VACIA, [
        ("q0", "a", "Z", "q0", "XXZ"), ("q0", "a", "X", "q0", "XXX"),
        ("q0", "b", "X", "q1", ""), ("q1", "b", "X", "q1", ""),
        ("q1", "", "Z", "q2", "")])


def pda359():
    # {aᵐbᵐcⁿ: m, n ≥ 1} por pila vacía.
    return _armar("Ej_359_am_bm_cn_pila_vacia", "abc", "ZX", ["q0", "q1", "q2", "q3"], [], PILA_VACIA, [
        ("q0", "a", "Z", "q0", "XZ"), ("q0", "a", "X", "q0", "XX"),
        ("q0", "b", "X", "q1", ""), ("q1", "b", "X", "q1", ""),
        ("q1", "c", "Z", "q2", "Z"), ("q2", "c", "Z", "q2", "Z"),
        ("q2", "", "Z", "q3", "")])


def pda360():
    # {aⁿbᵐaⁿ: m, n ≥ 1} por estado final.
    return _armar("Ej_360_an_bm_an_estado_final", "ab", "ZX", ["q0", "q1", "q2", "qf"], ["qf"], ESTADO_FINAL, [
        ("q0", "a", "Z", "q0", "XZ"), ("q0", "a", "X", "q0", "XX"),
        ("q0", "b", "X", "q1", "X"), ("q1", "b", "X", "q1", "X"),
        ("q1", "a", "X", "q2", ""), ("q2", "a", "X", "q2", ""),
        ("q2", "", "Z", "qf", "Z")])


def pda361b():
    # {aᵐbⁿ: n < m} por pila vacía: se apila por cada a, se desapila por cada b y, al final, tiene que quedar
    # al menos una X (la transición λ que desapila una X) antes de vaciar la pila.
    return _armar("Ej_361b_am_bn_n_menor_que_m_pila_vacia", "ab", "ZX", ["q0", "q1", "q2"], [], PILA_VACIA, [
        ("q0", "a", "Z", "q0", "XZ"), ("q0", "a", "X", "q0", "XX"),
        ("q0", "b", "X", "q1", ""), ("q1", "b", "X", "q1", ""),
        ("q0", "", "X", "q2", ""), ("q1", "", "X", "q2", ""),
        ("q2", "", "X", "q2", ""), ("q2", "", "Z", "q2", "")])


def pda361c():
    # El mismo lenguaje por estado final: q2 solo se alcanza si en el tope hay una X (queda al menos una a sin pareja).
    return _armar("Ej_361c_am_bn_n_menor_que_m_estado_final", "ab", "ZX", ["q0", "q1", "q2"], ["q2"], ESTADO_FINAL, [
        ("q0", "a", "Z", "q0", "XZ"), ("q0", "a", "X", "q0", "XX"),
        ("q0", "b", "X", "q1", ""), ("q1", "b", "X", "q1", ""),
        ("q0", "", "X", "q2", "X"), ("q1", "", "X", "q2", "X")])


def pda_anexo1():
    # El ejemplo del Anexo 1 del enunciado: L = {aⁿbⁿ: n ≥ 1}; X marca el fondo de la pila y Y es una a sin pareja.
    return AutomataPila("ab", "XY", ["q0", "q1", "q2"], "q0", ["q2"], [
        ("q0", "a", "X", "q0", "YX"), ("q0", "a", "Y", "q0", "YY"),
        ("q0", "b", "Y", "q1", ""), ("q1", "b", "Y", "q1", ""),
        ("q1", "", "X", "q2", "X")], "X", ESTADO_FINAL, "Anexo_1_an_bn")


def p_anexo1(w):
    n = len(w) // 2
    return n >= 1 and w == "a" * n + "b" * n


# ---------------------------------------------------------------------------
# Catálogo
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EjercicioDePila:
    clave: str
    numero: int
    titulo: str
    enunciado: str
    lenguaje: str
    criterio: str
    construir: object
    pertenece: object = None          # w -> bool; None si el ejercicio no define un lenguaje por su cuenta
    dentro: tuple = field(default_factory=tuple)
    fuera: tuple = field(default_factory=tuple)
    largo: int = 8                    # hasta qué longitud se compara el autómata con `pertenece`
    nota: str = ""

    def automata(self):
        return self.construir()

    def cadenas(self):
        return [(w, True) for w in self.dentro] + [(w, False) for w in self.fuera]

    def todas(self, largo=None):
        """Todas las cadenas sobre Σ de longitud 0 a `largo` (λ es la cadena vacía)."""
        return cadenas_hasta(self.automata().alfabeto, self.largo if largo is None else largo)


EJERCICIOS = {e.clave: e for e in (
    EjercicioDePila(
        "ej345", 345, "Ejercicio 345 de la Lista 5", "Autómata con pila, por estado de aceptación, para L = {0ⁿ1ⁿ : n ∈ ℕ}.",
        "L = {0ⁿ1ⁿ : n ≥ 0}", ESTADO_FINAL, pda345, p345,
        dentro=("", "01", "0011", "000111", "00001111"), fuera=("0", "1", "10", "001", "011", "0101", "00111", "0110"),
        nota="Se toma ℕ = {0, 1, 2, …}, así que λ pertenece al lenguaje."),
    EjercicioDePila(
        "ej346", 346, "Ejercicio 346 de la Lista 5", "Autómata con pila, por estado de aceptación, para L = {aⁱbʲcᵏ : i = j ó j = k}.",
        "L = {aⁱbʲcᵏ : i = j ó j = k}", ESTADO_FINAL, pda346, p346, largo=7,
        dentro=("", "a", "abc", "aabbcc", "aabb", "bbcc", "abcc", "aabbc", "c", "bc"),
        fuera=("abb", "aaabbc", "aabcc", "ba", "cb", "aabbbc", "abcab", "aaabcc"),
        nota="Es no determinista: la primera transición λ elige qué igualdad se va a comprobar."),
    EjercicioDePila(
        "ej347", 347, "Ejercicio 347 de la Lista 5", "Autómata con pila, por estado de aceptación, para el conjunto de las cadenas con el doble de ceros que de unos.",
        "L = {w ∈ {0,1}* : #₀(w) = 2·#₁(w)}", ESTADO_FINAL, pda347, p347,
        dentro=("", "001", "010", "100", "000011", "011000", "001001", "100100"),
        fuera=("0", "1", "00", "01", "11", "0011", "0001", "000111", "1100"),
        nota="La pila guarda la diferencia #₀ − 2·#₁: A por cada cero de más y B por cada par de ceros que falta."),
    EjercicioDePila(
        "ej348", 348, "Ejercicio 348 de la Lista 5", "Autómata con pila, por estado de aceptación, para las cadenas de {0,1}* en las que todo prefijo tiene al menos tantos ceros como unos.",
        "L = {w ∈ {0,1}* : todo prefijo tiene #₀ ≥ #₁}", ESTADO_FINAL, pda348, p348,
        dentro=("", "0", "01", "0011", "0101", "00100", "001011", "0010110"), fuera=("1", "10", "011", "0110", "0110110", "1100", "00111", "01011"),
        nota="λ pertenece al lenguaje (no hay prefijo que lo viole)."),
    EjercicioDePila(
        "ej349", 349, "Ejercicio 349 de la Lista 5", "Autómata con pila, por estado de aceptación, para L = {aⁿbᵐcⁿ⁺ᵐ : n, m ∈ ℕ}.",
        "L = {aⁿbᵐcⁿ⁺ᵐ : n, m ≥ 0}", ESTADO_FINAL, pda349, p349, largo=7,
        dentro=("", "ac", "bc", "aacc", "abcc", "aabccc", "abbccc", "aaaccc", "bbbccc"),
        fuera=("a", "b", "c", "abc", "abccc", "ccab", "aaccc", "aabbc", "ba", "aaacccc"),
        nota="Se toma ℕ = {0, 1, 2, …}."),
    EjercicioDePila(
        "ej350", 350, "Ejercicio 350 de la Lista 5", "Autómata con pila, por estado de aceptación, para L = {ω₁ω₂ : ω₁ ≠ ω₂ᴿ}, donde ω₂ᴿ es ω₂ leída al revés.",
        "L = {ω₁ω₂ : |ω₁| = |ω₂| y ω₁ ≠ ω₂ᴿ}, Σ = {0, 1}", ESTADO_FINAL, pda350, p350,
        dentro=("01", "10", "0001", "0010", "0111", "100101", "001101"), fuera=("", "0", "00", "11", "0110", "1001", "0000", "011110", "101101", "001100"),
        nota="Se interpreta con |ω₁| = |ω₂| (los no palíndromos de longitud par); ver la documentación."),
    EjercicioDePila(
        "ej351", 351, "Ejercicio 351 de la Lista 5", "Autómata con pila, por estado de aceptación, para L = {ab(ab)ⁿb(ba)ⁿ : n ∈ ℕ}.",
        "L = {ab(ab)ⁿb(ba)ⁿ : n ≥ 0}", ESTADO_FINAL, pda351, p351, largo=10,
        dentro=("abb", "ababbba", "abababbbaba", "ababababbbababa"), fuera=("", "ab", "abbba", "abab", "ababb", "abbb", "abbbaa", "ababbbab", "abbab"),
        nota="Se toma ℕ = {0, 1, 2, …}."),
    EjercicioDePila(
        "ej355", 355, "Ejercicio 355 de la Lista 5", "Diagrama del autómata P de la Figura 1 (Σ = Γ∖{α₀} = {0,1}, acepta por pila vacía) y sus descripciones instantáneas para ω = 1011.",
        "N(P): el lenguaje que P acepta por pila vacía", PILA_VACIA, pda355, None,
        dentro=(), fuera=(),
        nota="El diagrama es el de la Figura 1; α₀ se escribe Z, como en JFLAP."),
    EjercicioDePila(
        "ej356", 356, "Ejercicio 356 de la Lista 5", "Diagrama del autómata P de la Figura 2 (Σ = {0,1}, acepta por pila vacía) y sus descripciones instantáneas para ω = 0010001.",
        "N(P): el lenguaje que P acepta por pila vacía", PILA_VACIA, pda356, None,
        dentro=(), fuera=(),
        nota="El diagrama es el de la Figura 2; α₀ se escribe Z, como en JFLAP."),
    EjercicioDePila(
        "ej357", 357, "Ejercicio 357 de la Lista 5", "PDA que acepte por pila vacía L = {aⁿbᵐaⁿ : m, n ≥ 1}.",
        "L = {aⁿbᵐaⁿ : m, n ≥ 1}", PILA_VACIA, pda357, p357,
        dentro=("aba", "abba", "aabaa", "aabbaa", "aaabbbaaa"), fuera=("", "a", "ab", "aa", "abab", "abaa", "aab", "baa", "aabba", "abbbaa")),
    EjercicioDePila(
        "ej358", 358, "Ejercicio 358 de la Lista 5", "PDA que acepte por pila vacía L = {aⁿb²ⁿ : n ≥ 1}.",
        "L = {aⁿb²ⁿ : n ≥ 1}", PILA_VACIA, pda358, p358,
        dentro=("abb", "aabbbb", "aaabbbbbb"), fuera=("", "a", "ab", "abbb", "aabbb", "aabbbbb", "bba", "abab", "bb")),
    EjercicioDePila(
        "ej359", 359, "Ejercicio 359 de la Lista 5", "PDA que acepte por pila vacía L = {aᵐbᵐcⁿ : m, n ≥ 1}.",
        "L = {aᵐbᵐcⁿ : m, n ≥ 1}", PILA_VACIA, pda359, p359, largo=7,
        dentro=("abc", "abcc", "aabbc", "aabbcc", "aaabbbccc"), fuera=("", "ab", "c", "aabc", "abbc", "abcab", "aabbb", "cab", "acb")),
    EjercicioDePila(
        "ej360", 360, "Ejercicio 360 de la Lista 5", "PDA que acepte por estado final L = {aⁿbᵐaⁿ : m, n ≥ 1}.",
        "L = {aⁿbᵐaⁿ : m, n ≥ 1}", ESTADO_FINAL, pda360, p357,
        dentro=("aba", "abba", "aabaa", "aabbaa", "aaabbbaaa"), fuera=("", "a", "ab", "aa", "abab", "abaa", "aab", "baa", "aabba", "abbbaa")),
    EjercicioDePila(
        "ej361b", 361, "Ejercicio 361(b) de la Lista 5", "PDA que acepte por pila vacía L = {aᵐbⁿ : n < m}.",
        "L = {aᵐbⁿ : n < m}", PILA_VACIA, pda361b, p361,
        dentro=("a", "aa", "aab", "aaab", "aaabb", "aaaabb"), fuera=("", "b", "ab", "aabb", "abb", "ba", "aba", "bbaa", "aaabbb")),
    EjercicioDePila(
        "ej361c", 361, "Ejercicio 361(c) de la Lista 5", "PDA que acepte por estado final L = {aᵐbⁿ : n < m}.",
        "L = {aᵐbⁿ : n < m}", ESTADO_FINAL, pda361c, p361,
        dentro=("a", "aa", "aab", "aaab", "aaabb", "aaaabb"), fuera=("", "b", "ab", "aabb", "abb", "ba", "aba", "bbaa", "aaabbb")),
)}

# Gramática del ejercicio 361(a): a^m b^n con n < m es aʲ·a·(aᵏbᵏ) con j, k ≥ 0.
GRAMATICA_361A = "S -> aS | aT\nT -> aTb | λ"


def gramatica_361a():
    return Gramatica.desde_texto(GRAMATICA_361A, nombre="ej361a")


# Descripciones instantáneas que piden los ejercicios 352 a 356: número → (clave del ejercicio, cadena).
DESCRIPCIONES = {
    352: ("ej345", "00111"),
    353: ("ej346", "aabbcc"),
    354: ("ej346", "aaabbc"),
    355: ("ej355", "1011"),
    356: ("ej356", "0010001"),
}

ANEXO1 = EjercicioDePila(
    "anexo1", 0, "Ejemplo del Anexo 1 del enunciado", "L = {aⁿbⁿ : n ≥ 1}; X marca el fondo de la pila y Y es una a sin pareja.",
    "L = {aⁿbⁿ : n ≥ 1}", ESTADO_FINAL, pda_anexo1, p_anexo1,
    dentro=("ab", "aabb", "aaabbb", "aaaaaaabbbbbbb"), fuera=("", "a", "b", "aab", "abb", "ba", "abab", "aabbb"))

# Ejercicios con un lenguaje propio que se comprueba contra su predicado (todos menos las figuras 355 y 356).
CON_LENGUAJE = tuple(k for k, e in EJERCICIOS.items() if e.pertenece is not None)
