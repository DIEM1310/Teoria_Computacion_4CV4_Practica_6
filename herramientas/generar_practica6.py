"""Genera los archivos de autómatas de pila de la Práctica 6 en pilas/ (y la gramática 361(a) en gramaticas/).

Para cada autómata de src/lista5_pila.py escribe:
  <nombre>.jff        el autómata para JFLAP (<type>pda</type>)
  <nombre>.json       el mismo autómata en el formato propio del simulador
  <clave>_cadenas.txt las cadenas de prueba: «w<TAB>dentro» o «w<TAB>fuera» (λ es la cadena vacía). Son las del
                      catálogo más todas las cadenas de Σ* hasta la longitud 5. Para los ejercicios con predicado
                      (el lenguaje definido sin autómatas), dentro/fuera sale del predicado; para las figuras de
                      los ejercicios 355 y 356 y sus equivalentes por estado final, del software.
y el manifiesto manifiesto.txt (clave, archivo, criterio) que lee herramientas/jflap_practica6.js.

Además de los ejercicios, escribe los autómatas R de los ejercicios 355 y 356 (los mismos por estado final, con la
construcción de pila.py) y el ejemplo del Anexo 1 del enunciado.

Uso, desde la raíz del repositorio:   python herramientas/generar_practica6.py
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import formatos_pila as FP  # noqa: E402
import lista5_pila as L5  # noqa: E402
import pila as P  # noqa: E402

DESTINO = RAIZ / "pilas"
LARGO_JFLAP = 5          # hasta qué longitud se prueban todas las cadenas en JFLAP


def automatas():
    """[(clave, autómata, predicado o None, cadenas del catálogo)] en el orden en que se documentan."""
    salida = []
    for clave, e in L5.EJERCICIOS.items():
        salida.append((clave, e.automata(), e.pertenece, e.cadenas()))
    for clave in ("ej355", "ej356"):
        r = P.pila_vacia_a_estado_final(L5.EJERCICIOS[clave].automata(), nombre=f"Ej_{clave[2:]}_R_estado_final")
        salida.append((clave + "_R", r, None, []))
    salida.append(("anexo1", L5.ANEXO1.automata(), L5.ANEXO1.pertenece, L5.ANEXO1.cadenas()))
    return salida


def cadenas_de_prueba(clave, a, predicado, catalogo):
    vistas, filas = set(), []
    base = L5.EJERCICIOS.get(clave[:5]) if clave.endswith("_R") else None
    referencia = a if predicado is None else None
    if base is not None:                       # R se compara con el P del que viene: mismas cadenas, mismo veredicto
        referencia = L5.EJERCICIOS[clave[:5]].automata()
    candidatas = [w for w, _ in catalogo] + list(L5.cadenas_hasta(a.alfabeto, LARGO_JFLAP))
    for w in candidatas:
        if w in vistas:
            continue
        vistas.add(w)
        filas.append((w, predicado(w) if predicado is not None else referencia.acepta(w)))
    return filas


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    manifiesto, trazas = [], []
    for clave, a, predicado, catalogo in automatas():
        FP.guardar_archivo_pila(a, DESTINO / f"{a.nombre}.json")
        if clave == "anexo1":          # el Anexo usa X como fondo de la pila y JFLAP siempre empieza con Z: solo .json
            continue
        FP.guardar_archivo_pila(a, DESTINO / f"{a.nombre}.jff")
        with open(DESTINO / f"{clave}_cadenas.txt", "w", encoding="utf-8", newline="\n") as f:
            for w, dentro in cadenas_de_prueba(clave, a, predicado, catalogo):
                f.write(f"{w or 'λ'}\t{'dentro' if dentro else 'fuera'}\n")
        manifiesto.append(f"{clave}\t{a.nombre}.jff\t{a.criterio}\n")
        elegidas = [w for w, _ in catalogo]
        for de, w in L5.DESCRIPCIONES.values():
            if clave in (de, de + "_R") and w not in elegidas:
                elegidas.append(w)
        if predicado is None:          # las figuras 355 y 356 y sus equivalentes por estado final
            elegidas += [w for w in ("", "0", "1", "00", "01", "10", "11", "0110") if w not in elegidas]
        trazas += [f"{clave}\t{w or 'λ'}\n" for w in elegidas]
    with open(DESTINO / "manifiesto.txt", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(manifiesto)
    with open(DESTINO / "trazas.txt", "w", encoding="utf-8", newline="\n") as f:
        f.writelines(trazas)
    L5.gramatica_361a().guardar_jff(RAIZ / "gramaticas" / "ej361a.jff")
    print("Escritos:", *sorted(p.name for p in DESTINO.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
