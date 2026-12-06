"""Gramáticas de la Lista 5 que usa la Práctica 5 y los conjuntos de cadenas con que se comprueba la equivalencia.

Los ejercicios 341, 343 y 344 son los de la Lista 5. La gramática propia del Ejercicio 1 (clave «propia»)
reúne en una sola gramática lo que pide el enunciado: producciones λ (A → λ), producciones unitarias
(B → A y S → C) y símbolos inútiles (C no deriva ninguna cadena de terminales y D no se alcanza desde S).
Genera λ, así que sirve también para explicar qué pasa con esa cadena en las formas normales, y tiene
recursividad izquierda (B → Bb), que es lo que hace falta para ver completo el método de Greibach.
Su lenguaje es { aⁿ cⁱ bᵐ : n, i ≥ 0, m ≥ n }.
"""

from dataclasses import dataclass, field

from gramaticas import Gramatica


@dataclass(frozen=True)
class EjercicioDeGramatica:
    clave: str
    titulo: str
    texto: str
    dentro: tuple = field(default_factory=tuple)   # cadenas que pertenecen al lenguaje (sin λ)
    fuera: tuple = field(default_factory=tuple)    # cadenas que no pertenecen

    def gramatica(self):
        return Gramatica.desde_texto(self.texto, nombre=self.clave)

    def cadenas(self):
        return [(w, True) for w in self.dentro] + [(w, False) for w in self.fuera]


EJERCICIOS = {
    "ej341": EjercicioDeGramatica(
        "ej341", "Ejercicio 341 de la Lista 5",
        "S -> aAbB\nA -> aA | a\nB -> bB | b",
        dentro=("aabb", "aaabb", "aabbb", "aaabbb", "aaaabbbb"),
        fuera=("ab", "aab", "abb", "bbaa", "aabba")),
    "ej343": EjercicioDeGramatica(
        "ej343", "Ejercicio 343 de la Lista 5",
        "S -> abSb | a | aAb\nA -> bS | aAAb",
        dentro=("a", "abab", "abababb", "aabababb", "ababababbb"),
        fuera=("b", "ab", "aab", "abb", "baba")),
    "ej344": EjercicioDeGramatica(
        "ej344", "Ejercicio 344 de la Lista 5",
        "S -> aAB | bBA\nA -> aA | λ\nB -> bB | λ",
        dentro=("a", "b", "ab", "aabb", "bbaa"),
        fuera=("aba", "bab", "abab", "baab", "bbaba")),
    "propia": EjercicioDeGramatica(
        "propia", "Gramática propia (con producciones λ, unitarias y símbolos inútiles)",
        "S -> aSb | AB | C\nA -> cA | λ\nB -> A | Bb | b\nC -> dC\nD -> eD | e",
        dentro=("ab", "abb", "cb", "aacbb", "ccbbb"),
        fuera=("ba", "aab", "bc", "acab", "abc")),
}

# Gramáticas sobre las que se calcula la Forma Normal de Chomsky (Ejercicio 1) y la de Greibach (Ejercicio 2).
PARA_CHOMSKY = ("ej341", "ej343", "propia")
PARA_GREIBACH = ("ej344", "propia")

# Hasta qué longitud se compara el lenguaje de la original y el de la transformada, con Earley.
LARGO_DE_COMPARACION = 8
