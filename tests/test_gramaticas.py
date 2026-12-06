"""Pruebas de las gramáticas y sus formas normales (Práctica 5, Ejercicios 1 y 2): src/gramaticas.py y src/lista5.py.

La equivalencia de cada transformación se comprueba con el reconocedor de Earley, que no usa ninguna forma
normal: se comparan todas las cadenas hasta cierta longitud en la gramática original y en la transformada.
"""

from pathlib import Path

import pytest

import controlador as K
import gramaticas as G
import lista5
from gramaticas import Gramatica

RAIZ = Path(K.RAIZ)
CLAVES = list(lista5.EJERCICIOS)


def gramatica(clave):
    return lista5.EJERCICIOS[clave].gramatica()


def sigma_de(clave):
    """Alfabeto de las cadenas que sí pueden estar en el lenguaje (sin los terminales de los símbolos inútiles)."""
    return sorted(gramatica(clave).quitar_inutiles().terminales())


def igual_lenguaje(g1, g2, sigma, largo, sin_lambda=False):
    probadas, dentro, diferencias = G.comparar(g1, g2, largo, sigma)
    if sin_lambda:
        diferencias = [w for w in diferencias if w != ""]
    assert diferencias == [], f"difieren en {diferencias[:5]}"
    return probadas, dentro


# ---------------------------------------------------------------------------
# Lectura y escritura
# ---------------------------------------------------------------------------

def test_desde_texto_lee_producciones_alternativas_y_lambda():
    g = Gramatica.desde_texto("S -> aSb | λ\nA -> a | ε | ^ | aA")
    assert g.inicial == "S"
    assert g.reglas["S"] == ["aSb", ""]
    assert g.reglas["A"] == ["a", "", "aA"]


def test_el_inicial_es_el_lado_izquierdo_de_la_primera_produccion():
    assert Gramatica.desde_texto("B -> b\nS -> B").inicial == "B"


@pytest.mark.parametrize("texto", ["S aSb", "a -> b", "", "S -> a\nab -> b"])
def test_un_texto_mal_formado_se_rechaza(texto):
    with pytest.raises(G.ErrorDeGramatica):
        Gramatica.desde_texto(texto)


def test_jff_ida_y_vuelta_conserva_la_gramatica():
    for clave in CLAVES:
        g = gramatica(clave)
        assert Gramatica.desde_jff(g.a_jff()).igual_a(g)


def test_el_jff_pone_primero_las_producciones_del_inicial_y_escribe_lambda_vacia():
    g = Gramatica.desde_texto("S -> A\nA -> λ | a")
    jff = g.a_jff()
    assert "<type>grammar</type>" in jff and "<right/>" in jff
    assert jff.index("<left>S</left>") < jff.index("<left>A</left>")


def test_un_jff_que_no_es_gramatica_se_rechaza():
    with pytest.raises(G.ErrorDeGramatica):
        Gramatica.desde_jff("<structure><type>fa</type></structure>")


@pytest.mark.parametrize("clave", CLAVES)
def test_los_jff_entregados_son_los_que_genera_el_programa(clave):
    carpeta = RAIZ / "gramaticas"
    g = gramatica(clave)
    assert (carpeta / f"{clave}_original.jff").read_text(encoding="utf-8") == g.a_jff()
    if clave in lista5.PARA_CHOMSKY:
        assert (carpeta / f"{clave}_cnf.jff").read_text(encoding="utf-8") == g.a_cnf()[1].a_jff()
    if clave in lista5.PARA_GREIBACH:
        assert (carpeta / f"{clave}_gnf.jff").read_text(encoding="utf-8") == g.a_gnf()[1].a_jff()


# ---------------------------------------------------------------------------
# Las gramáticas de la práctica
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("clave", CLAVES)
def test_las_cadenas_de_la_prueba_estan_donde_se_dice(clave):
    g = gramatica(clave)
    ejercicio = lista5.EJERCICIOS[clave]
    assert len(ejercicio.dentro) >= 5 and len(ejercicio.fuera) >= 5
    for w in ejercicio.dentro:
        assert g.acepta(w), w
    for w in ejercicio.fuera:
        assert not g.acepta(w), w


def test_la_gramatica_propia_tiene_lambda_unitarias_e_inutiles():
    g = gramatica("propia")
    assert g.tiene_lambda() and g.genera_lambda()
    assert g.unitarias()                                       # B → A y S → C
    no_productivas, inalcanzables = g.simbolos_inutiles()
    assert no_productivas == ["C"] and inalcanzables == ["D"]
    assert g.anulables() == {"S", "A", "B"}


def test_el_lenguaje_de_la_gramatica_propia_es_a_n_c_i_b_m_con_m_mayor_o_igual_que_n():
    g = gramatica("propia")
    for n in range(0, 4):
        for i in range(0, 3):
            for m in range(0, 6):
                assert g.acepta("a" * n + "c" * i + "b" * m) == (m >= n), (n, i, m)
    assert not g.acepta("ba") and not g.acepta("cab")


# ---------------------------------------------------------------------------
# Eliminación de λ, de unitarias y de símbolos inútiles
# ---------------------------------------------------------------------------

def test_quitar_lambda_agrega_las_variantes_sin_las_anulables():
    g = Gramatica.desde_texto("S -> aAb\nA -> aA | λ")
    sin = g.quitar_lambda()
    assert sin.reglas["S"] == ["aAb", "ab"] and sin.reglas["A"] == ["aA", "a"]
    assert not sin.tiene_lambda()


def test_si_el_inicial_es_anulable_quitar_lambda_pierde_la_cadena_vacia_como_jflap():
    g = gramatica("propia")
    sin = g.quitar_lambda()
    assert not sin.acepta("") and g.acepta("")
    igual_lenguaje(g, sin, "abc", 6, sin_lambda=True)


def test_conservar_lambda_agrega_un_inicial_nuevo_que_no_aparece_a_la_derecha():
    g = gramatica("propia")
    con = g.quitar_lambda(conservar_lambda=True)
    assert con.inicial != g.inicial and con.reglas[con.inicial] == [g.inicial, ""]
    assert not any(con.inicial in r for rs in con.reglas.values() for r in rs)
    assert con.acepta("")
    igual_lenguaje(g, con, "abc", 6)


def test_quitar_unitarias_deja_ninguna_y_conserva_el_lenguaje():
    g = gramatica("propia").quitar_lambda(conservar_lambda=True)
    sin = g.quitar_unitarias()
    assert sin.unitarias() == []
    igual_lenguaje(g, sin, "abc", 6)


def test_las_unitarias_de_un_ciclo_se_quitan_sin_ciclarse():
    g = Gramatica.desde_texto("S -> A | a\nA -> B\nB -> A | b")
    sin = g.quitar_unitarias()
    assert sin.unitarias() == []
    igual_lenguaje(g, sin, "ab", 4)


def test_quitar_inutiles_primero_las_no_productivas_y_despues_las_inalcanzables():
    # A no deriva nada (solo aA) y B solo se alcanza desde ella o desde nadie: primero cae A y B queda inalcanzable.
    h = Gramatica.desde_texto("S -> a | A\nA -> aA\nB -> b")
    assert h.simbolos_inutiles() == (["A"], ["B"])
    sin = h.quitar_inutiles()
    assert set(sin.variables()) == {"S"} and sin.reglas["S"] == ["a"]
    # Una variable que solo se alcanza desde otra que sí se alcanza no es inútil
    g = Gramatica.desde_texto("S -> a | A\nA -> aA | B\nB -> b")
    assert g.simbolos_inutiles() == ([], []) and g.quitar_inutiles().igual_a(g)


def test_si_el_inicial_no_es_productivo_el_lenguaje_es_vacio():
    g = Gramatica.desde_texto("S -> aS")
    limpia = g.quitar_inutiles()
    assert limpia.reglas == {"S": []}
    assert not limpia.acepta("") and not limpia.acepta("a")


# ---------------------------------------------------------------------------
# Forma Normal de Chomsky
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("clave", CLAVES)
def test_la_forma_normal_de_chomsky_es_chomsky_y_equivalente(clave):
    g = gramatica(clave)
    pasos, cnf = g.a_cnf()
    assert cnf.es_cnf()
    sigma = sigma_de(clave)
    igual_lenguaje(g, cnf, sigma, 8)
    # y las cadenas del enunciado
    for w, dentro in lista5.EJERCICIOS[clave].cadenas():
        assert cnf.acepta(w) == dentro


def test_las_etapas_de_chomsky_de_la_gramatica_propia_son_las_de_jflap_en_su_orden():
    g = gramatica("propia")
    pasos, cnf = g.a_cnf()
    titulos = [t for t, _ in pasos]
    assert titulos == ["Gramática original", "Eliminación de producciones λ", "Eliminación de producciones unitarias",
                       "Eliminación de símbolos inútiles", "Terminales a variables",
                       "Lados derechos de longitud mayor que 2"]
    sin_lambda, sin_unitarias, sin_inutiles = pasos[1][1], pasos[2][1], pasos[3][1]
    assert not any("" in rs for v, rs in sin_lambda.reglas.items() if v != sin_lambda.inicial)
    assert sin_unitarias.unitarias() == []
    assert set(sin_inutiles.variables()) == {"E", "S", "A", "B"}          # C y D desaparecen


def test_chomsky_de_341_a_mano():
    pasos, cnf = gramatica("ej341").a_cnf()
    assert cnf.reglas == {"S": ["CF"], "A": ["CA", "a"], "B": ["DB", "b"], "C": ["a"], "D": ["b"],
                          "E": ["DB"], "F": ["AE"]}


def test_chomsky_de_343_tiene_las_variables_esperadas():
    _, cnf = gramatica("ej343").a_cnf()
    assert cnf.es_cnf() and len(cnf.reglas) == 8
    assert all(len(r) in (1, 2) for rs in cnf.reglas.values() for r in rs)


def test_cada_paso_de_chomsky_que_no_cambia_nada_no_aparece():
    pasos, _ = gramatica("ej341").a_cnf()
    assert [t for t, _ in pasos] == ["Gramática original", "Terminales a variables",
                                     "Lados derechos de longitud mayor que 2"]     # no hay λ, unitarias ni inútiles


def test_chomsky_con_lambda_conserva_la_cadena_vacia_solo_en_el_inicial_nuevo():
    g = gramatica("propia")
    _, cnf = g.a_cnf(conservar_lambda=True)
    assert cnf.acepta("") and "" in cnf.reglas[cnf.inicial]
    assert all("" not in rs for v, rs in cnf.reglas.items() if v != cnf.inicial)
    _, sin = g.a_cnf(conservar_lambda=False)
    assert not sin.acepta("") and sin.es_cnf()
    igual_lenguaje(g, sin, "abc", 6, sin_lambda=True)


def test_en_cnf_una_cadena_de_longitud_n_se_deriva_en_2n_menos_1_pasos():
    _, cnf = gramatica("ej343").a_cnf()
    for w in ("a", "abab", "abababb"):
        _, acepta, arbol = cnf.cyk(w)
        assert acepta
        internos = _contar_nodos(arbol)
        assert internos == 2 * len(w) - 1


def _contar_nodos(arbol):
    return 1 + sum(_contar_nodos(h) for h in arbol.hijos if isinstance(h, G.Arbol))


# ---------------------------------------------------------------------------
# CYK
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("clave", ["ej341", "ej343", "propia"])
def test_cyk_coincide_con_earley_y_el_arbol_deriva_la_cadena(clave):
    g = gramatica(clave)
    _, cnf = g.a_cnf()
    for w in G.cadenas_hasta(sigma_de(clave), 6):
        tabla, acepta, arbol = cnf.cyk(w)
        if w == "":
            assert acepta == g.acepta(w)
            continue
        assert acepta == g.acepta(w), w
        if acepta:
            assert arbol.simbolo == cnf.inicial and arbol.palabra() == w
            _comprobar_arbol(cnf, arbol)
        else:
            assert arbol is None


def _comprobar_arbol(g, nodo):
    hijos = tuple(h.simbolo if isinstance(h, G.Arbol) else h for h in nodo.hijos)
    assert "".join(hijos) in g.reglas[nodo.simbolo]
    for h in nodo.hijos:
        if isinstance(h, G.Arbol):
            _comprobar_arbol(g, h)


def test_cyk_exige_forma_normal_de_chomsky():
    with pytest.raises(G.ErrorDeGramatica):
        gramatica("ej341").cyk("aabb")


def test_la_tabla_cyk_de_una_cadena_conocida():
    _, cnf = gramatica("ej341").a_cnf()
    tabla, acepta, _ = cnf.cyk("aabb")
    assert acepta
    assert "S" in tabla[(0, 4)]                                     # (F → AE también deriva aabb)
    assert tabla[(0, 1)] == {"A", "C"}                              # «a» lo derivan A → a y C → a
    assert tabla[(2, 3)] == {"B", "D"}                              # «b» lo derivan B → b y D → b


def test_el_arbol_se_dibuja_con_una_fila_por_nodo():
    _, cnf = gramatica("ej341").a_cnf()
    _, _, arbol = cnf.cyk("aabb")
    texto = arbol.en_texto()
    assert texto.splitlines()[0] == "S"
    assert len(texto.splitlines()) == _contar_nodos(arbol) + len("aabb")        # nodos internos + hojas


# ---------------------------------------------------------------------------
# Forma Normal de Greibach
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("clave", CLAVES)
def test_la_forma_normal_de_greibach_es_greibach_y_equivalente(clave):
    g = gramatica(clave)
    pasos, gnf = g.a_gnf()
    assert gnf.es_gnf()
    igual_lenguaje(g, gnf, sigma_de(clave), 8)
    for w, dentro in lista5.EJERCICIOS[clave].cadenas():
        assert gnf.acepta(w) == dentro


def test_greibach_de_344_solo_necesita_quitar_lambda():
    pasos, gnf = gramatica("ej344").a_gnf()
    assert gnf.reglas["S"] == ["aAB", "aA", "aB", "a", "bBA", "bB", "bA", "b"]
    assert gnf.reglas["A"] == ["aA", "a"] and gnf.reglas["B"] == ["bB", "b"]
    assert [t for t, _, _ in pasos][1] == "Eliminación de producciones λ"


def test_greibach_de_la_gramatica_propia_elimina_la_recursividad_izquierda_de_b():
    g = gramatica("propia")
    pasos, gnf = g.a_gnf()
    detalles = [d for _, _, d in pasos if "recursividad" in d]
    assert len(detalles) == 1 and "B" in detalles[0]
    assert gnf.es_gnf()
    # B → Bb | b | cA | c se reemplaza por B → b | cA | c | bE | cAE | cE con E → b | bE
    assert sorted(gnf.reglas["B"]) == sorted(["b", "cA", "c", "bE", "cAE", "cE"])
    assert sorted(gnf.reglas["E"]) == sorted(["b", "bE"])
    # λ se conserva con un inicial nuevo
    assert gnf.acepta("") and "" in gnf.reglas[gnf.inicial]
    assert not any(gnf.inicial in r for rs in gnf.reglas.values() for r in rs)


def test_greibach_con_sustitucion_en_orden_creciente():
    # A1 → A2 a: hay que sustituir A2 en A1 antes de que empiece con terminal
    g = Gramatica.desde_texto("S -> AB | a\nA -> BS | b\nB -> SA | a")
    pasos, gnf = g.a_gnf()
    assert gnf.es_gnf()
    igual_lenguaje(g, gnf, "ab", 8)


def test_greibach_con_recursividad_izquierda_indirecta():
    g = Gramatica.desde_texto("S -> Aa | b\nA -> Sc | d")
    pasos, gnf = g.a_gnf()
    assert gnf.es_gnf()
    igual_lenguaje(g, gnf, "abcd", 6)


def test_greibach_no_cambia_una_gramatica_que_ya_esta_en_greibach():
    g = Gramatica.desde_texto("S -> aSB | b\nB -> b")
    _, gnf = g.a_gnf()
    assert g.es_gnf() and gnf.es_gnf()
    igual_lenguaje(g, gnf, "ab", 8)


def test_en_greibach_una_cadena_de_longitud_n_se_deriva_en_n_pasos():
    g = gramatica("ej344").a_gnf()[1]
    for w in ("a", "ab", "aabb", "bbaa"):
        derivacion = _derivar_por_la_izquierda(g, w)
        assert derivacion is not None and len(derivacion) == len(w)


def _derivar_por_la_izquierda(g, w):
    """Lista de producciones de una derivación más a la izquierda de w en una gramática en GNF (busca con retroceso)."""
    def buscar(forma, resto):
        if not forma:
            return [] if not resto else None
        v = forma[0]
        for r in g.reglas[v]:
            if r and resto and r[0] == resto[0]:
                siguiente = buscar(r[1:] + forma[1:], resto[1:])
                if siguiente is not None:
                    return [(v, r)] + siguiente
        return None
    return buscar(g.inicial, w)


def test_es_gnf_y_es_cnf_rechazan_lo_que_no_son():
    assert not gramatica("ej341").es_gnf() and not gramatica("ej341").es_cnf()
    assert Gramatica.desde_texto("S -> a").es_gnf() and Gramatica.desde_texto("S -> a").es_cnf()
    assert not Gramatica.desde_texto("S -> aS | λ").es_gnf()            # S → λ con S a la derecha


# ---------------------------------------------------------------------------
# Forma de Backus-Naur
# ---------------------------------------------------------------------------

def test_bnf_de_la_gramatica_341():
    assert gramatica("ej341").a_bnf() == ('<S> ::= "a" <A> "b" <B>\n'
                                         '<A> ::= "a" <A> | "a"\n'
                                         '<B> ::= "b" <B> | "b"')


def test_bnf_escribe_la_cadena_vacia_y_omite_las_variables_sin_producciones():
    texto = gramatica("propia").a_bnf()
    assert '<A> ::= "c" <A> | ""' in texto
    assert texto.splitlines()[0] == '<S> ::= "a" <S> "b" | <A> <B> | <C>'


# ---------------------------------------------------------------------------
# Resultados de JFLAP guardados en evidencias
# ---------------------------------------------------------------------------

def test_la_salida_de_jflap_dice_que_todas_las_cadenas_dieron_lo_esperado():
    """evidencias/practica5/jflap_salida.txt la escribe herramientas/jflap_practica5.js con las clases de JFLAP 7.1."""
    texto = (RAIZ / "evidencias" / "practica5" / "jflap_salida.txt").read_text(encoding="utf-8")
    assert "Exception" not in texto and texto.rstrip().endswith("exit 0")
    resultados = [l.split("	") for l in texto.splitlines() if "resultado:" in l]
    por_etiqueta = {}
    for campos in resultados:
        por_etiqueta.setdefault(campos[1], []).append(campos[2])
    for etiqueta in ("original", "transformada con variables de una letra", "greibach"):
        assert por_etiqueta[etiqueta] and all("10 de 10" in r for r in por_etiqueta[etiqueta]), etiqueta
    assert sum("CYK" in l and "DISCREPA" in l for l in texto.splitlines()) == 0   # CYK de JFLAP: siempre como se espera


def gramatica_de_jflap(ruta):
    """Lee un .jff que escribió JFLAP, cuyas variables nuevas se llaman «B(a)», «D(1)»…, cambiándolas por letras sueltas."""
    import re
    texto = ruta.read_text(encoding="utf-8")
    nombres = sorted(set(re.findall(r"[A-Z]\([^)]*\)", texto)))
    libres = [c for c in "WXYZVUTQPOMLKJIHGFE" if c not in texto]
    for nombre, letra in zip(nombres, libres):
        texto = texto.replace(nombre, letra)
    return Gramatica.desde_jff(texto)


@pytest.mark.parametrize("clave", G_JFLAP := ["ej341", "ej343", "propia"])
def test_la_forma_normal_de_chomsky_que_escribio_jflap_es_chomsky_y_equivalente_a_la_original(clave):
    jflap = gramatica_de_jflap(RAIZ / "gramaticas" / f"{clave}_cnf_jflap.jff")
    original = gramatica(clave)
    assert jflap.es_cnf() and jflap.inicial == original.inicial        # el inicial va primero en el archivo
    igual_lenguaje(original, jflap, sigma_de(clave), 8, sin_lambda=True)   # JFLAP no conserva λ
    assert jflap.acepta("") is False
