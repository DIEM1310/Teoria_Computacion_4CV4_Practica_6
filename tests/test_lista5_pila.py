"""Pruebas de los ejercicios 345 a 361 de la Lista 5 (Práctica 6, apartado 2.3).

1. Cada autómata acepta exactamente el lenguaje del ejercicio: se compara con un predicado que define el lenguaje sin
   usar autómatas, sobre todas las cadenas de Σ* hasta una longitud, y con las cadenas del catálogo.
2. Se compara el software con JFLAP: `evidencias/practica6/jflap_salida.txt` lo produce
   `herramientas/jflap_practica6.js` con las clases de JFLAP 7.1 (veredicto de cada cadena y, para las cadenas de
   `pilas/trazas.txt`, las configuraciones a las que llega JFLAP en cada paso). Aquí se exige que el software dé el mismo
   veredicto y las mismas configuraciones en cada paso.
3. Los archivos de `pilas/` (los que se abren en JFLAP) son los autómatas de `src/lista5_pila.py`.
4. Las descripciones instantáneas de los ejercicios 352 a 356.
"""

from pathlib import Path

import pytest

import formatos_pila as FP
import lista5_pila as L5
import pila as P

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "pilas"
SALIDA_JFLAP = RAIZ / "evidencias" / "practica6" / "jflap_salida.txt"
CLAVES = list(L5.EJERCICIOS)


# ---------------------------------------------------------------------------
# El autómata reconoce el lenguaje del ejercicio
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("clave", L5.CON_LENGUAJE)
def test_el_automata_acepta_exactamente_el_lenguaje(clave):
    e = L5.EJERCICIOS[clave]
    a = e.automata()
    mal = [w for w in e.todas() if a.acepta(w) != e.pertenece(w)]
    assert mal == [], f"{clave}: el autómata y el lenguaje difieren en {mal[:5]}"


@pytest.mark.parametrize("clave", CLAVES)
def test_cadenas_del_catalogo(clave):
    e = L5.EJERCICIOS[clave]
    a = e.automata()
    for w, dentro in e.cadenas():
        assert a.acepta(w) is dentro, f"{clave}: {w!r}"
        if e.pertenece is not None:
            assert e.pertenece(w) is dentro, f"{clave}: el catálogo contradice al predicado en {w!r}"


@pytest.mark.parametrize("clave", L5.CON_LENGUAJE)
def test_el_catalogo_tiene_cadenas_que_si_y_que_no_pertenecen(clave):
    e = L5.EJERCICIOS[clave]
    assert e.dentro and e.fuera


@pytest.mark.parametrize("clave", CLAVES)
def test_el_criterio_de_aceptacion_es_el_que_pide_el_ejercicio(clave):
    por_pila_vacia = {"ej355", "ej356", "ej357", "ej358", "ej359", "ej361b"}
    esperado = P.PILA_VACIA if clave in por_pila_vacia else P.ESTADO_FINAL
    assert L5.EJERCICIOS[clave].criterio == esperado == L5.EJERCICIOS[clave].automata().criterio


@pytest.mark.parametrize("clave", CLAVES)
def test_los_autómatas_estan_completos_y_usan_la_z_de_jflap(clave):
    a = L5.EJERCICIOS[clave].automata()
    assert a.validar() == [] and a.fondo == "Z" and a.nombre.startswith("Ej_" + clave[2:5])
    assert set(a.alfabeto) <= set("012abc")
    if a.criterio == P.PILA_VACIA:
        assert not a.finales


def test_los_autómatas_de_los_ejercicios_345_a_351_aceptan_por_estado_final():
    for n in range(345, 352):
        assert L5.EJERCICIOS[f"ej{n}"].criterio == P.ESTADO_FINAL


def test_ejercicio_346_es_no_determinista_y_345_con_lambda():
    assert not L5.EJERCICIOS["ej346"].automata().es_determinista()
    assert L5.EJERCICIOS["ej345"].automata().tiene_lambda()
    assert L5.EJERCICIOS["ej348"].automata().es_determinista()


def test_ejercicio_350_interpretacion_con_la_misma_longitud():
    e = L5.EJERCICIOS["ej350"]
    a = e.automata()
    # Sin exigir |ω₁| = |ω₂|, toda cadena no vacía estaría en el lenguaje (ω₁ = λ y ω₂ = ω).
    assert not a.acepta("0") and not a.acepta("011")
    assert a.acepta("01") and a.acepta("0001") and not a.acepta("0110")
    for w in e.todas(6):
        if len(w) % 2:
            assert not a.acepta(w)


def test_ejercicio_361_las_tres_partes_son_el_mismo_lenguaje():
    g = L5.gramatica_361a()
    b, c = L5.EJERCICIOS["ej361b"].automata(), L5.EJERCICIOS["ej361c"].automata()
    for w in L5.cadenas_hasta("ab", 9):
        assert g.acepta(w) == b.acepta(w) == c.acepta(w) == L5.p361(w), w
    assert b.criterio == P.PILA_VACIA and c.criterio == P.ESTADO_FINAL


def test_ejercicios_357_y_360_son_el_mismo_lenguaje_con_distinto_criterio():
    por_vacia, por_final = L5.EJERCICIOS["ej357"].automata(), L5.EJERCICIOS["ej360"].automata()
    for w in L5.cadenas_hasta("ab", 9):
        assert por_vacia.acepta(w) == por_final.acepta(w) == L5.p357(w), w


@pytest.mark.parametrize("clave", ["ej355", "ej356"])
def test_el_automata_r_por_estado_final_equivale_al_de_la_figura(clave):
    p = L5.EJERCICIOS[clave].automata()
    r = P.pila_vacia_a_estado_final(p)
    for w in L5.cadenas_hasta("01", 10):
        assert r.acepta(w) == p.acepta(w), w
    assert any(p.acepta(w) for w in L5.cadenas_hasta("01", 8))


def test_la_figura_1_y_la_figura_2_como_en_la_lista():
    f1, f2 = L5.EJERCICIOS["ej355"].automata(), L5.EJERCICIOS["ej356"].automata()
    assert f1.estados == ["A"] and f1.inicial == "A" and len(f1.transiciones()) == 6
    assert f2.estados == ["A", "B"] and f2.inicial == "A" and len(f2.transiciones()) == 11
    assert sorted(t.etiqueta() for t in f1.transiciones()) == sorted(
        ["0, Z / 00", "1, Z / 11", "0, 0 / λ", "0, 1 / 0", "1, 0 / 1", "1, 1 / λ"])
    assert sorted(t.etiqueta() for t in f2.transiciones() if t.desde == "A" and t.hacia == "B") == ["0, 1 / λ", "1, 1 / 00"]
    assert sorted(t.etiqueta() for t in f2.transiciones() if t.desde == "B" and t.hacia == "A") == ["0, 0 / 00", "0, 1 / λ"]
    assert sorted(t.etiqueta() for t in f2.transiciones() if t.desde == t.hacia == "B") == ["0, 0 / 1", "1, 1 / 11"]


# ---------------------------------------------------------------------------
# Descripciones instantáneas (ejercicios 352 a 356)
# ---------------------------------------------------------------------------

def _cadena_de_descripciones(clave, w):
    c = L5.EJERCICIOS[clave].automata().ejecutar(w)
    return c, [P.descripciones_instantaneas(cam) for cam in c.caminos()]


def test_ejercicio_352_00111_con_el_345_se_rechaza():
    c, cadenas = _cadena_de_descripciones("ej345", "00111")
    assert not c.aceptada
    assert "(q0, 00111, Z) ⊢ (q0, 0111, ZX) ⊢ (q0, 111, ZXX) ⊢ (q1, 11, ZX) ⊢ (q1, 1, Z) ⊢ (qf, 1, Z)" in cadenas


def test_ejercicio_353_aabbcc_con_el_346_se_acepta_por_las_dos_ramas():
    c, cadenas = _cadena_de_descripciones("ej346", "aabbcc")
    assert c.aceptada
    caminos = [cam for cam in c.caminos() if cam.aceptado]
    assert {cam.nodos[1].configuracion.estado for cam in caminos} == {"q1", "q4"}      # i = j y j = k
    assert caminos[0].nodos[-1].configuracion.restante == "" and caminos[0].nodos[-1].configuracion.estado in ("q3", "q7")


def test_ejercicio_354_aaabbc_con_el_346_se_rechaza():
    c, cadenas = _cadena_de_descripciones("ej346", "aaabbc")
    assert not c.aceptada and not c.truncado
    assert not any(cam.aceptado for cam in c.caminos())
    assert all(cam.nodos[-1].configuracion.restante or cam.nodos[-1].configuracion.estado not in ("q3", "q7")
               for cam in c.caminos())


def test_ejercicio_355_1011_con_la_figura_1():
    c, cadenas = _cadena_de_descripciones("ej355", "1011")
    assert cadenas == ["(A, 1011, Z) ⊢ (A, 011, 11) ⊢ (A, 11, 10) ⊢ (A, 1, 11) ⊢ (A, λ, 1)"]
    assert not c.aceptada                      # la pila no queda vacía: queda un 1


def test_ejercicio_356_0010001_con_la_figura_2():
    c, cadenas = _cadena_de_descripciones("ej356", "0010001")
    assert c.aceptada
    camino = next(cam for cam in c.caminos() if cam.aceptado)
    assert P.descripciones_instantaneas(camino) == (
        "(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 100) ⊢ (B, 001, 101) ⊢ (A, 01, 10) ⊢ (A, 1, 1) ⊢ (A, λ, λ)")


def test_las_cadenas_de_descripciones_estan_declaradas():
    assert sorted(L5.DESCRIPCIONES) == [352, 353, 354, 355, 356]
    for clave, w in L5.DESCRIPCIONES.values():
        assert clave in L5.EJERCICIOS
        assert all(c in L5.EJERCICIOS[clave].automata().alfabeto for c in w)


# ---------------------------------------------------------------------------
# Los archivos de pilas/ son los de src/lista5_pila.py
# ---------------------------------------------------------------------------

def _con_su_nombre():
    for clave, e in L5.EJERCICIOS.items():
        yield clave, e.automata()
    for clave in ("ej355", "ej356"):
        yield clave + "_R", P.pila_vacia_a_estado_final(L5.EJERCICIOS[clave].automata(), nombre=f"Ej_{clave[2:]}_R_estado_final")


@pytest.mark.parametrize("clave,a", list(_con_su_nombre()), ids=lambda x: x if isinstance(x, str) else "")
def test_los_archivos_jff_y_json_son_los_autómatas_del_codigo(clave, a):
    assert (CARPETA / f"{a.nombre}.jff").is_file(), "falta: python herramientas/generar_practica6.py"
    assert FP.leer_archivo_pila(CARPETA / f"{a.nombre}.jff") == a
    assert FP.leer_archivo_pila(CARPETA / f"{a.nombre}.json") == a


def test_el_anexo_1_esta_como_json():
    a = L5.ANEXO1.automata()
    assert FP.leer_archivo_pila(CARPETA / f"{a.nombre}.json") == a and a.fondo == "X"


def test_el_manifiesto_lista_todos_los_automatas():
    filas = [l.split("\t") for l in (CARPETA / "manifiesto.txt").read_text(encoding="utf-8").splitlines()]
    assert [f[0] for f in filas] == CLAVES + ["ej355_R", "ej356_R"]
    for clave, archivo, criterio in filas:
        assert (CARPETA / archivo).is_file() and (CARPETA / f"{clave}_cadenas.txt").is_file()
        assert criterio in (P.ESTADO_FINAL, P.PILA_VACIA)


# ---------------------------------------------------------------------------
# Comparación con JFLAP
# ---------------------------------------------------------------------------

def _leer_salida_de_jflap():
    sim, gen, resumen = {}, {}, {}
    for linea in SALIDA_JFLAP.read_text(encoding="utf-8").splitlines():
        p = linea.split("\t")
        if p[0] == "SIM":
            sim[(p[1], "" if p[2] == "λ" else p[2])] = (p[3] == "acepta", p[4])
        elif p[0] == "GEN":
            gen.setdefault((p[1], "" if p[2] == "λ" else p[2]), {})[int(p[3])] = set(p[4].split(" "))
        elif p[0] == "RESUMEN":
            resumen[p[1]] = p[2]
        elif p[0] == "TOTAL":
            resumen["TOTAL"] = p[1]
    return sim, gen, resumen


def _automatas_por_clave():
    d = {clave: a for clave, a in _con_su_nombre()}
    return d


def _compacta(c):
    return f"({c.estado},{c.restante or 'λ'},{c.pila or 'λ'})"


def test_la_salida_de_jflap_existe_y_no_tiene_discrepancias():
    assert SALIDA_JFLAP.is_file(), "falta evidencias/practica6/jflap_salida.txt (herramientas/jflap_practica6.js)"
    sim, gen, resumen = _leer_salida_de_jflap()
    assert sim and gen
    assert [k for k, (_, estado) in sim.items() if estado != "ok"] == []
    antes, _, despues = resumen["TOTAL"].split()[:3]
    assert antes == despues and int(antes) > 1000


def test_jflap_y_el_software_dan_el_mismo_veredicto_en_cada_cadena():
    sim, _, resumen = _leer_salida_de_jflap()
    autos = _automatas_por_clave()
    claves = {k for k, _ in sim}
    assert claves == set(autos)
    for (clave, w), (jflap_acepta, _) in sim.items():
        assert autos[clave].acepta(w) is jflap_acepta, f"{clave} con {w!r}"


def test_jflap_y_el_software_llegan_a_las_mismas_configuraciones_en_cada_paso():
    _, gen, _ = _leer_salida_de_jflap()
    autos = _automatas_por_clave()
    assert len(gen) > 150
    for (clave, w), por_paso in gen.items():
        c = autos[clave].ejecutar(w)
        propias = {k: {_compacta(c.nodos[i].configuracion) for i in indices} for k, indices in enumerate(c.generaciones)}
        assert propias == por_paso, f"{clave} con {w!r}"


def test_las_cadenas_de_las_descripciones_estan_entre_las_comparadas_con_jflap():
    _, gen, _ = _leer_salida_de_jflap()
    for clave, w in L5.DESCRIPCIONES.values():
        assert (clave, w) in gen


def test_las_cadenas_de_prueba_de_pilas_coinciden_con_el_catalogo():
    for clave, e in L5.EJERCICIOS.items():
        filas = [l.split("\t") for l in (CARPETA / f"{clave}_cadenas.txt").read_text(encoding="utf-8").splitlines()]
        archivo = {("" if w == "λ" else w): d == "dentro" for w, d in filas}
        for w, dentro in e.cadenas():
            assert archivo[w] is dentro
        a = e.automata()
        assert all(a.acepta(w) is d for w, d in archivo.items())
