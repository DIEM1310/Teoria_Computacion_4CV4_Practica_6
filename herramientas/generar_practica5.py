"""Genera los archivos de gramáticas de la Práctica 5 en gramaticas/.

Para cada gramática de src/lista5.py escribe:
  <clave>_original.jff    la gramática capturada en JFLAP (Ejercicio 1; para 344 y la propia, también Ejercicio 2)
  <clave>_cnf.jff         su Forma Normal de Chomsky calculada con src/gramaticas.py (la que usa el software)
  <clave>_gnf.jff         su Forma Normal de Greibach (solo 344 y la propia)
  <clave>_cadenas.txt     las cadenas de la prueba de equivalencia: «w<TAB>dentro» o «w<TAB>fuera»

Uso, desde la raíz del repositorio:   python herramientas/generar_practica5.py
(Los _cnf_jflap.jff, la transformación hecha por las clases de JFLAP, los escribe herramientas/jflap_practica5.js.)
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import lista5  # noqa: E402

DESTINO = RAIZ / "gramaticas"


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    for clave, e in lista5.EJERCICIOS.items():
        g = e.gramatica()
        g.guardar_jff(DESTINO / f"{clave}_original.jff")
        if clave in lista5.PARA_CHOMSKY:
            _, cnf = g.a_cnf()
            cnf.guardar_jff(DESTINO / f"{clave}_cnf.jff")
        if clave in lista5.PARA_GREIBACH:
            _, gnf = g.a_gnf()
            gnf.guardar_jff(DESTINO / f"{clave}_gnf.jff")
        with open(DESTINO / f"{clave}_cadenas.txt", "w", encoding="utf-8", newline="\n") as f:
            for w, dentro in e.cadenas():
                f.write(f"{w}\t{'dentro' if dentro else 'fuera'}\n")
    print("Escritos:", *sorted(p.name for p in DESTINO.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
