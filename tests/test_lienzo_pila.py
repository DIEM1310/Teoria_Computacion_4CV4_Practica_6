"""Pruebas del dibujo y de la simulación gráfica de autómatas de pila (src/lienzo.py y src/lienzo_flet.py, Práctica 6).

Se reutiliza el lienzo de la Práctica 5. Aquí se comprueba que un autómata de pila se dibuja con las etiquetas
`lee, retira / apila`, con los estados inicial y finales distinguidos, y que la simulación gráfica recorre un
camino del cómputo mostrando el estado, la entrada pendiente, el tope y la pila completa, y resaltando el estado y la
transición de cada paso. Sin abrir ninguna ventana.
"""

import pytest

import flet.canvas as cv

import lienzo as Z
import lienzo_flet as LF
import lista5_pila as L5
import pila as P
from pila import AutomataPila

CLAVES = list(L5.EJERCICIOS)


def autos():
    return [(k, e.automata()) for k, e in L5.EJERCICIOS.items()] + [("anexo1", L5.ANEXO1.automata())]


def textos_de_aristas(esc):
    return {f.arista: f.valor for f in esc.formas if isinstance(f, Z.Texto) and f.arista}


def cajas_de_etiquetas(esc):
    return [(f.arista, Z._caja_de_etiqueta((f.x, f.y), f.valor)) for f in esc.formas if isinstance(f, Z.Texto) and f.arista]


# ---------------------------------------------------------------------------
# Dibujo
# ---------------------------------------------------------------------------

def test_un_automata_de_pila_se_reconoce_como_tal():
    assert Z.es_de_pila(L5.EJERCICIOS["ej345"].automata())
    from automata import Automata
    assert not Z.es_de_pila(Automata("ab"))


@pytest.mark.parametrize("clave,a", autos(), ids=[k for k, _ in autos()])
def test_cada_transicion_aparece_en_la_etiqueta_de_su_flecha(clave, a):
    esc = Z.escena(a)
    etiquetas = textos_de_aristas(esc)
    for t in a.transiciones():
        assert t.etiqueta() in etiquetas[(t.desde, t.hacia)].split("\n"), (clave, t)
    assert set(etiquetas) == {(t.desde, t.hacia) for t in a.transiciones()}
    # una línea por transición
    assert sum(len(v.split("\n")) for v in etiquetas.values()) == len(a.transiciones())


@pytest.mark.parametrize("clave,a", autos(), ids=[k for k, _ in autos()])
def test_estado_inicial_y_estados_finales_se_distinguen(clave, a):
    esc = Z.escena(a)
    circulos = esc.circulos_de_estado()
    assert set(circulos) == set(a.estados)
    dobles = [f for f in esc.formas if isinstance(f, Z.Circulo) and f.estado is None]
    assert len(dobles) == len([q for q in a.estados if a.es_aceptacion(q)])
    flechas_de_entrada = [f for f in esc.formas if isinstance(f, Z.Curva) and f.arista is None]
    assert len(flechas_de_entrada) == 1                      # solo el estado inicial tiene flecha sin origen
    inicial = circulos[a.inicial]
    assert flechas_de_entrada[0].puntos[1][0] < inicial.x - inicial.radio + 1


def test_con_pila_vacia_no_se_dibuja_ningun_doble_circulo():
    a = L5.EJERCICIOS["ej357"].automata()
    assert not [f for f in Z.escena(a).formas if isinstance(f, Z.Circulo) and f.estado is None]


@pytest.mark.parametrize("clave,a", autos(), ids=[k for k, _ in autos()])
def test_posiciones_distintas_y_etiquetas_sin_tapar_estados_ni_otras_etiquetas(clave, a):
    pos = Z.posiciones_de_lienzo(a)
    assert len(set(pos.values())) == len(a.estados)
    esc = Z.escena(a, pos)
    circulos = esc.circulos_de_estado()
    cajas = cajas_de_etiquetas(esc)
    for arista, caja in cajas:
        for q, c in circulos.items():
            assert not Z._caja_choca_circulo(caja, (c.x, c.y), c.radio), (clave, arista, q)
    for i, (a1, c1) in enumerate(cajas):
        for a2, c2 in cajas[i + 1:]:
            assert not Z._cajas_se_cruzan(c1, c2), (clave, a1, a2)
    for q, c in circulos.items():
        assert 0 < c.x < esc.ancho and 0 < c.y < esc.alto


def test_las_etiquetas_de_varias_lineas_miden_mas():
    ancho1, alto1 = Z._medidas_de_etiqueta("a, Z / XZ")
    ancho3, alto3 = Z._medidas_de_etiqueta("a, Z / XZ\nb, X / λ\nλ, Z / Z")
    assert alto1 == 20 and alto3 == 17 * 3 + 4 and ancho1 == ancho3 == 8 * 9 + 8


def test_los_ciclos_de_la_figura_1_llevan_las_seis_transiciones():
    esc = Z.escena(L5.EJERCICIOS["ej355"].automata())
    assert len(textos_de_aristas(esc)[("A", "A")].split("\n")) == 6
    assert ("A", "A") in esc.curvas_de_transicion()


def test_un_automata_de_automata_finito_sigue_igual():
    """Las etiquetas de un autómata finito siguen separadas por comas, de una línea."""
    from test_automata import termina_en_01
    esc = Z.escena(termina_en_01())
    assert all("\n" not in v for v in textos_de_aristas(esc).values())


# ---------------------------------------------------------------------------
# Simulación gráfica
# ---------------------------------------------------------------------------

def test_simulacion_de_aabb_en_el_anexo_1():
    sim = Z.SimulacionPila(L5.ANEXO1.automata(), "aabb")
    assert sim.aceptada and sim.camino_acepta and sim.ultimo == 5
    esperado = [("q0", "aabb", "X"), ("q0", "abb", "XY"), ("q0", "bb", "XYY"), ("q1", "b", "XY"), ("q1", "", "X"), ("q2", "", "X")]
    visto = []
    sim.al_inicio()
    while True:
        visto.append((sim.estado(), sim.por_leer(), sim.pila()))
        if sim.terminada:
            break
        sim.siguiente()
    assert visto == esperado


def test_navegacion_adelante_y_atras_con_tope_y_limites():
    sim = Z.SimulacionPila(L5.ANEXO1.automata(), "aabb")
    assert sim.k == 0 and sim.estado() == "q0" and sim.tope() == "X" and sim.transicion_usada() is None
    assert sim.anterior() == 0                                   # no pasa del principio
    assert sim.siguiente() == 1 and sim.tope() == "Y" and sim.pila() == "XY"
    assert sim.siguiente() == 2 and sim.pila() == "XYY"
    assert sim.anterior() == 1 and sim.pila() == "XY"
    assert sim.al_final() == 5 and sim.terminada and sim.siguiente() == 5
    assert sim.al_inicio() == 0 and sim.ir_a(99) == 5 and sim.ir_a(-3) == 0
    assert sim.leida(3) == "aab" and sim.por_leer(3) == "b"


def test_leida_y_por_leer_se_complementan_en_cada_paso():
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej345"].automata(), "0011")
    for k in range(sim.ultimo + 1):
        assert sim.leida(k) + sim.por_leer(k) == "0011"
    assert sim.leida(sim.ultimo) == "0011" and sim.por_leer(sim.ultimo) == ""


def test_las_transiciones_lambda_no_consumen_entrada_en_la_simulacion():
    sim = Z.SimulacionPila(L5.ANEXO1.automata(), "aabb")
    sim.ir_a(5)
    t = sim.transicion_usada()
    assert t.lee == "" and sim.por_leer(5) == sim.por_leer(4) == "" and sim.pila(5) == sim.pila(4)
    sim2 = Z.SimulacionPila(L5.EJERCICIOS["ej346"].automata(), "abc")
    assert any(sim2.transicion_usada(k) is not None and sim2.transicion_usada(k).lee == "" and sim2.por_leer(k) == sim2.por_leer(k - 1)
               for k in range(1, sim2.ultimo + 1))


def test_se_resalta_el_estado_y_la_transicion_de_cada_paso():
    a = L5.ANEXO1.automata()
    sim = Z.SimulacionPila(a, "aabb")
    for k in range(sim.ultimo + 1):
        sim.ir_a(k)
        esc = sim.escena()
        assert esc.estados_activos() == {sim.estado()}
        usada = sim.transicion_usada()
        if usada is None:
            assert esc.transiciones_resaltadas() == frozenset()
        else:
            assert esc.transiciones_resaltadas() == {(usada.desde, usada.hacia)}
            assert sim.transiciones_usadas() == ((usada.desde, usada.etiqueta(), usada.hacia),)
    # la flecha resaltada se dibuja más gruesa y con otro color
    sim.ir_a(1)
    esc = sim.escena()
    curva = esc.curvas_de_transicion()[("q0", "q0")]
    assert curva.resaltada and curva.color == Z.RESALTADO and curva.grosor > 2
    otra = esc.curvas_de_transicion()[("q1", "q2")]
    assert not otra.resaltada and otra.color == Z.TRAZO


def test_la_etiqueta_de_la_flecha_resaltada_va_en_negrita():
    sim = Z.SimulacionPila(L5.ANEXO1.automata(), "ab")
    sim.ir_a(1)
    esc = sim.escena()
    resaltadas = [f for f in esc.formas if isinstance(f, Z.Texto) and f.arista and f.negrita]
    assert [f.arista for f in resaltadas] == [("q0", "q0")]


def test_configuraciones_del_paso_distingue_por_estado_entrada_y_pila():
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej346"].automata(), "aabbcc")
    sim.ir_a(1)
    del_paso = sim.configuraciones_del_paso()
    assert {c.estado for c in del_paso} == {"q1", "q4"}          # el no determinismo: las dos ramas
    assert len(set(del_paso)) == len(del_paso)
    assert sim.configuracion() in del_paso and sim.es_del_camino(sim.configuracion())
    assert sim.configuraciones_del_paso(0) == [P.Configuracion("q0", "aabbcc", "Z")]
    assert sim.configuraciones_del_paso(10_000) == []


def test_varios_caminos_se_pueden_recorrer_uno_por_uno():
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej346"].automata(), "aabbcc")
    assert len(sim.caminos) > 2 and sim.camino_acepta and sim.indice_de_camino == 0
    sim.ir_a(3)
    assert sim.usar_camino(len(sim.caminos) - 1) == len(sim.caminos) - 1
    assert sim.k == 0 and not sim.camino_acepta
    assert sim.usar_camino(10_000) == len(sim.caminos) - 1 and sim.usar_camino(-5) == 0
    assert sim.aceptada                                          # el veredicto es de toda la cadena, no del camino


def test_cadena_rechazada_muestra_el_camino_que_mas_consumio_y_por_que():
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej345"].automata(), "00111")
    assert not sim.aceptada and not sim.camino_acepta
    sim.al_final()
    assert sim.por_leer() == "1" and "se bloquea" in sim.motivo_de_final()
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej345"].automata(), "001")
    sim.al_final()
    assert not sim.aceptada and sim.por_leer() == "" and "no es un estado final" in sim.motivo_de_final()
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej355"].automata(), "1011")
    sim.al_final()
    assert "la pila no quedó vacía" in sim.motivo_de_final() and sim.pila() == "1"


def test_motivo_de_aceptacion():
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej345"].automata(), "01")
    sim.al_final()
    assert "estado qf es final" in sim.motivo_de_final()
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej357"].automata(), "aba")
    sim.al_final()
    assert sim.pila() == "" and "la pila quedó vacía" in sim.motivo_de_final()


@pytest.mark.parametrize("clave", CLAVES)
def test_la_simulacion_llega_al_mismo_veredicto_que_el_automata(clave):
    e = L5.EJERCICIOS[clave]
    a = e.automata()
    for w, dentro in e.cadenas() or [("01", None), ("0110", None)]:
        sim = Z.SimulacionPila(a, w)
        assert sim.aceptada == a.acepta(w)
        if dentro is not None:
            assert sim.aceptada is dentro
        assert sim.camino_acepta == sim.aceptada                  # el primer camino es el que acepta, si lo hay
        sim.al_final()
        c = sim.configuracion()
        assert a.acepta_configuracion(c) == sim.camino_acepta


def test_cada_paso_de_la_simulacion_usa_una_transicion_aplicable():
    a = L5.EJERCICIOS["ej347"].automata()
    sim = Z.SimulacionPila(a, "001100")
    for i in range(len(sim.caminos)):
        sim.usar_camino(i)
        for k in range(1, sim.ultimo + 1):
            antes, ahora = sim.configuracion(k - 1), sim.configuracion(k)
            assert (sim.transicion_usada(k), ahora) in a.sucesoras(antes)


def test_cadena_vacia():
    sim = Z.SimulacionPila(L5.EJERCICIOS["ej345"].automata(), "")
    assert sim.aceptada and sim.leida() == "" and sim.por_leer() == ""
    assert Z.SimulacionPila(L5.EJERCICIOS["ej357"].automata(), "").aceptada is False


# ---------------------------------------------------------------------------
# Capa de Flet con eventos simulados
# ---------------------------------------------------------------------------

def test_formas_de_flet_con_un_automata_de_pila():
    esc = Z.escena(L5.EJERCICIOS["ej356"].automata())
    formas = LF.formas_de_flet(esc)
    textos = [f for f in formas if isinstance(f, cv.Text)]
    assert any("\n" in f.value for f in textos) and any(f.value == "A" for f in textos)
    assert len(formas) >= len(esc.formas)


def test_el_lienzo_se_pinta_y_conserva_las_posiciones_de_un_automata_de_pila():
    a = L5.EJERCICIOS["ej345"].automata()
    lienzo = LF.LienzoAutomata(a, 700, 380)
    assert lienzo.escena is not None and set(lienzo.posiciones) == set(a.estados)
    lienzo.arrastrar_a("q1", 400.0, 250.0)
    lienzo.guardar_posiciones()
    assert a.posiciones["q1"] == pytest.approx((400.0, 250.0), abs=1.0)
    sim = Z.SimulacionPila(a, "0011")
    sim.ir_a(3)
    lienzo.poner(a, sim.activos(), sim.transiciones_usadas())
    assert lienzo.escena.estados_activos() == {"q1"}
    assert lienzo.posiciones["q1"] == pytest.approx((400.0, 250.0), abs=1.0)
    assert len(lienzo.escena.transiciones_resaltadas()) == 1
