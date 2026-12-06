"""Pruebas del dibujo sobre el lienzo y de la simulación gráfica (Práctica 5, Ejercicio 3.3).

Se prueba el cálculo (src/lienzo.py), que no depende de Flet: posiciones únicas, geometría de ciclos y de
flechas en ambos sentidos, arrastre, y que lo que se resalta en cada paso es exactamente el recorrido que calcula
el simulador de las prácticas anteriores y llega al mismo veredicto. Después, la capa de Flet (src/lienzo_flet.py)
con eventos simulados.
"""

import itertools
import math
import random
import re
from pathlib import Path
from types import SimpleNamespace

import flet.canvas as cv
import pytest

import controlador as K
import expresiones as X
import formatos as F
import lienzo as Z
import lienzo_flet as LF
from automata import Automata
from test_automata import anexo3, ejercicio_192, par_de_ceros, termina_en_01

RAIZ = Path(K.RAIZ)
ARCHIVOS = sorted((RAIZ / "automatas").rglob("*.jff"))


def cargar(ruta):
    return F.leer_archivo(ruta)


def ida_y_vuelta():
    """q0 y q1 con flechas en los dos sentidos, un ciclo en cada uno y una λ."""
    a = Automata("ab")
    for q in ("q0", "q1", "q2"):
        a.agregar_estado(q)
    a.inicial = "q0"
    a.marcar_aceptacion("q2", True)
    a.agregar_transicion("q0", "a", "q1")
    a.agregar_transicion("q1", "b", "q0")
    a.agregar_transicion("q0", "b", "q0")
    a.agregar_transicion("q1", "a", "q1")
    a.agregar_transicion("q1", "", "q2")
    return a


def cadenas(sigma, largo):
    return ["".join(t) for n in range(largo + 1) for t in itertools.product(sigma, repeat=n)]


def distinto_y_sin_tocarse(pos, radios):
    nombres = list(pos)
    assert len(set(pos.values())) == len(pos), "dos estados con la misma posición"
    for i, a in enumerate(nombres):
        for b in nombres[i + 1:]:
            d = math.hypot(pos[a][0] - pos[b][0], pos[a][1] - pos[b][1])
            assert d >= radios[a] + radios[b], f"{a} y {b} se encimen"


# ---------------------------------------------------------------------------
# Posiciones iniciales
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("ruta", ARCHIVOS, ids=lambda r: r.relative_to(RAIZ / "automatas").as_posix())
def test_la_disposicion_inicial_da_a_cada_estado_una_posicion_unica(ruta):
    a = cargar(ruta)
    if not a.estados:
        pytest.skip("autómata vacío")
    radios = Z.radios_de(a)
    inicial = Z.disposicion_inicial(a)
    assert set(inicial) == set(a.estados)
    assert len(set(inicial.values())) == len(a.estados)
    # y la que se usa para dibujar (con las coordenadas del .jff si las trae) tampoco repite posiciones
    distinto_y_sin_tocarse(Z.posiciones_de_lienzo(a), radios)


def test_la_disposicion_inicial_pone_el_estado_inicial_a_la_izquierda_y_por_capas():
    a = termina_en_01()
    pos = Z.disposicion_inicial(a)
    xs = {q: pos[q][0] for q in a.estados}
    assert xs[a.inicial] == min(xs.values())
    # un estado más lejos del inicial queda más a la derecha
    sucesor = next(r for _, _, r in a.transiciones() if r != a.inicial)
    assert xs[sucesor] > xs[a.inicial]


def test_una_capa_muy_ancha_se_parte_en_columnas_sin_repetir_posiciones():
    a = Automata("a")
    a.agregar_estado("raiz")
    a.inicial = "raiz"
    for i in range(15):
        a.agregar_estado(f"h{i}")
        a.agregar_transicion("raiz", "a", f"h{i}")
    pos = Z.disposicion_inicial(a)
    assert len(set(pos.values())) == 16
    assert max(y for _, y in pos.values()) - min(y for _, y in pos.values()) <= Z.SEPARACION_Y * (Z.MAX_FILAS - 1)


def test_los_estados_inaccesibles_tambien_reciben_posicion():
    a = par_de_ceros()
    a.agregar_estado("suelto")
    pos = Z.disposicion_inicial(a)
    assert "suelto" in pos and len(set(pos.values())) == len(a.estados)


def test_dos_estados_con_las_mismas_coordenadas_en_el_archivo_se_separan():
    a = par_de_ceros()
    a.posiciones = {q: (100.0, 100.0) for q in a.estados}
    distinto_y_sin_tocarse(Z.posiciones_de_lienzo(a), Z.radios_de(a))


def test_las_posiciones_que_ya_tiene_el_automata_se_respetan():
    a = termina_en_01()
    a.posiciones = {q: (200.0 + 150 * i, 150.0 + 30 * i) for i, q in enumerate(a.estados)}
    pos = Z.posiciones_de_lienzo(a)
    assert pos == {q: a.posiciones[q] for q in a.estados}


def test_un_estado_nuevo_recibe_posicion_sin_mover_a_los_demas():
    a = termina_en_01()
    a.posiciones = {q: (200.0 + 150 * i, 150.0) for i, q in enumerate(a.estados)}
    antes = dict(a.posiciones)
    a.agregar_estado("nuevo")
    pos = Z.posiciones_de_lienzo(a)
    assert all(pos[q] == antes[q] for q in antes)
    distinto_y_sin_tocarse(pos, Z.radios_de(a))


# ---------------------------------------------------------------------------
# Arrastre
# ---------------------------------------------------------------------------

def test_arrastrar_un_estado_sobre_otro_deja_las_posiciones_unicas_y_el_arrastrado_donde_se_soltó():
    a = ejercicio_192()
    radios = Z.radios_de(a)
    pos = Z.posiciones_de_lienzo(a)
    q, otro = a.estados[0], a.estados[1]
    x, y = pos[otro]
    nuevas = Z.mover_estado(pos, radios, q, x, y)
    assert nuevas[q] == (x, y)
    distinto_y_sin_tocarse(nuevas, radios)


def test_arrastres_al_azar_nunca_repiten_posicion_ni_encima_estados():
    rng = random.Random(5)
    a = Automata("01")
    for i in range(8):
        a.agregar_estado(f"q{i}")
    a.inicial = "q0"
    radios = Z.radios_de(a)
    pos = Z.disposicion_inicial(a)
    for _ in range(300):
        q = rng.choice(a.estados)
        pos = Z.mover_estado(pos, radios, q, rng.uniform(-50, 900), rng.uniform(-50, 700), ancho=900, alto=700)
        distinto_y_sin_tocarse(pos, radios)


def test_un_estado_no_sale_del_lienzo_al_arrastrarlo():
    a = par_de_ceros()
    radios = Z.radios_de(a)
    pos = Z.posiciones_de_lienzo(a)
    q = a.estados[0]
    nuevas = Z.mover_estado(pos, radios, q, -500, -500, ancho=600, alto=400)
    assert nuevas[q][0] >= Z.minimo_x(radios[q]) and nuevas[q][1] >= Z.minimo_y(radios[q])
    nuevas = Z.mover_estado(pos, radios, q, 9999, 9999, ancho=600, alto=400)
    assert nuevas[q][0] <= 600 - Z.holgura(radios[q]) and nuevas[q][1] <= 400 - Z.holgura(radios[q])


def test_estado_en_encuentra_el_circulo_que_contiene_el_punto():
    a = par_de_ceros()
    radios = Z.radios_de(a)
    pos = Z.posiciones_de_lienzo(a)
    for q in a.estados:
        x, y = pos[q]
        assert Z.estado_en(pos, radios, x + radios[q] - 1, y) == q
    assert Z.estado_en(pos, radios, -10, -10) is None


# ---------------------------------------------------------------------------
# Geometría de la escena
# ---------------------------------------------------------------------------

def test_la_escena_dibuja_estados_inicial_aceptacion_y_etiquetas():
    a = termina_en_01()
    e = Z.escena(a)
    assert set(e.circulos_de_estado()) == set(a.estados)
    anillos = [f for f in e.formas if isinstance(f, Z.Circulo) and f.estado is None]
    assert len(anillos) == len(a.aceptacion)                       # un aro interior por estado de aceptación
    flecha_inicial = [f for f in e.formas if isinstance(f, Z.Curva) and f.arista is None]
    assert len(flecha_inicial) == 1                                # la flecha sin origen del estado inicial
    p = e.circulos_de_estado()[a.inicial]
    assert flecha_inicial[0].puntos[-1][0] < p.x - p.radio + 1
    etiquetas = {t.arista: t.valor for t in e.formas if isinstance(t, Z.Texto) and t.arista}
    assert etiquetas[("q0", "q1")] == "0" or "0" in etiquetas.values()


def test_la_transicion_lambda_se_escribe_lambda():
    a = ida_y_vuelta()
    textos = {t.valor for t in Z.escena(a).formas if isinstance(t, Z.Texto) and t.arista}
    assert "λ" in textos


def test_un_ciclo_es_una_curva_cubica_sobre_el_mismo_estado():
    a = ida_y_vuelta()
    e = Z.escena(a)
    ciclo = e.curvas_de_transicion()[("q0", "q0")]
    assert ciclo.tipo == "cubica"
    c = e.circulos_de_estado()["q0"]
    for x, y in (ciclo.puntos[0],):
        assert math.hypot(x - c.x, y - c.y) == pytest.approx(c.radio, abs=1.0)    # sale del borde del círculo


def test_flechas_en_ambos_sentidos_no_se_encima_y_se_curvan_a_lados_opuestos():
    a = ida_y_vuelta()
    e = Z.escena(a)
    ida, vuelta = e.curvas_de_transicion()[("q0", "q1")], e.curvas_de_transicion()[("q1", "q0")]
    assert ida.tipo == vuelta.tipo == "cuadratica"
    c1, c2 = ida.puntos[1], vuelta.puntos[1]
    assert math.hypot(c1[0] - c2[0], c1[1] - c2[1]) >= 2 * 34.0 - 1e-6          # puntos de control a lados opuestos
    pos = {q: (c.x, c.y) for q, c in e.circulos_de_estado().items()}
    (x0, y0), (x1, y1) = pos["q0"], pos["q1"]
    lado = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)           # de qué lado de la recta q0-q1 cae
    assert lado(c1) * lado(c2) < 0
    # las etiquetas no se tocan
    etiquetas = [t for t in e.formas if isinstance(t, Z.Texto) and t.arista in (("q0", "q1"), ("q1", "q0"))]
    a1, a2 = (Z._caja_de_etiqueta((t.x, t.y), t.valor) for t in etiquetas)
    assert not Z._cajas_se_cruzan(a1, a2)


def test_una_flecha_sola_va_recta_si_no_atraviesa_ningun_estado():
    a = Automata("a")
    for q in ("p", "q"):
        a.agregar_estado(q)
    a.inicial = "p"
    a.agregar_transicion("p", "a", "q")
    assert Z.escena(a).curvas_de_transicion()[("p", "q")].tipo == "recta"


def test_una_flecha_que_atravesaria_otro_estado_se_curva_para_librarlo():
    a = Automata("a")
    for q in ("p", "m", "q"):
        a.agregar_estado(q)
    a.inicial = "p"
    a.agregar_transicion("p", "a", "q")
    pos = {"p": (100.0, 160.0), "m": (250.0, 160.0), "q": (400.0, 160.0)}     # m está justo en medio de p y q
    e = Z.escena(a, pos)
    curva = e.curvas_de_transicion()[("p", "q")]
    assert curva.tipo == "cuadratica"
    radios = Z.radios_de(a)
    for k in range(1, 20):
        t = k / 20
        punto = Z._en_cuadratica(curva.puntos[0], curva.puntos[1], curva.puntos[2], t)
        assert math.hypot(punto[0] - 250.0, punto[1] - 160.0) >= radios["m"]


def test_el_ciclo_sale_por_el_lado_donde_no_hay_otras_flechas():
    a = Automata("a")
    for q in ("p", "q"):
        a.agregar_estado(q)
    a.inicial = "p"
    a.agregar_transicion("p", "a", "p")
    a.agregar_transicion("p", "a", "q")
    # q está arriba de p: el ciclo no debe salir hacia arriba, donde está la flecha
    pos = {"p": (200.0, 300.0), "q": (200.0, 120.0)}
    e = Z.escena(a, pos)
    ciclo = e.curvas_de_transicion()[("p", "p")]
    c1, c2 = ciclo.puntos[1], ciclo.puntos[2]
    cima = ((c1[0] + c2[0]) / 2 - 200.0, (c1[1] + c2[1]) / 2 - 300.0)           # hacia dónde apunta el ciclo
    hacia_arriba = (0.0, -1.0)
    coseno = (cima[0] * hacia_arriba[0] + cima[1] * hacia_arriba[1]) / math.hypot(*cima)
    assert coseno < 0.1                                                          # a 84° o más de la flecha que sube


@pytest.mark.parametrize("ruta", [r for r in ARCHIVOS if len(cargar(r).estados) <= 3],
                         ids=lambda r: r.relative_to(RAIZ / "automatas").as_posix())
def test_en_los_autómatas_chicos_las_etiquetas_no_se_encima(ruta):
    a = cargar(ruta)
    pos = Z.posiciones_de_lienzo(a)
    radios = Z.radios_de(a)
    textos = [t for t in Z.escena(a, pos).formas if isinstance(t, Z.Texto) and t.arista]
    cajas = [Z._caja_de_etiqueta((t.x, t.y), t.valor) for t in textos]
    for i, c in enumerate(cajas):
        assert not any(Z._cajas_se_cruzan(c, d) for d in cajas[i + 1:]), "dos etiquetas se tocan"
        assert not any(Z._caja_choca_circulo(c, pos[q], radios[q]) for q in pos), "una etiqueta tapa un estado"


def test_el_ejemplo_de_cuatro_estados_y_trece_transiciones_no_encima_etiquetas():
    a = cargar(RAIZ / "automatas" / "conversiones" / "Ej_198_afnd.jff")
    pos = Z.posiciones_de_lienzo(a)
    radios = Z.radios_de(a)
    textos = [t for t in Z.escena(a, pos).formas if isinstance(t, Z.Texto) and t.arista]
    cajas = [Z._caja_de_etiqueta((t.x, t.y), t.valor) for t in textos]
    assert len(cajas) == 8 or len(cajas) >= 8
    for i, c in enumerate(cajas):
        assert not any(Z._cajas_se_cruzan(c, d) for d in cajas[i + 1:])
        assert not any(Z._caja_choca_circulo(c, pos[q], radios[q]) for q in pos)


def test_el_diagrama_vacio_y_el_de_un_estado_se_calculan():
    vacio = Automata("ab")
    assert Z.escena(vacio, {}).formas == ()
    uno = Automata("ab")
    uno.agregar_estado("q0")
    uno.inicial = "q0"
    assert set(Z.escena(uno).circulos_de_estado()) == {"q0"}


def test_el_lienzo_es_mas_grande_que_el_diagrama():
    a = ejercicio_192()
    pos = Z.posiciones_de_lienzo(a)
    e = Z.escena(a, pos)
    radios = Z.radios_de(a)
    assert e.ancho >= max(x + radios[q] for q, (x, _) in pos.items())
    assert e.alto >= max(y + radios[q] for q, (_, y) in pos.items())


# ---------------------------------------------------------------------------
# Simulación gráfica
# ---------------------------------------------------------------------------

def automatas_de_prueba():
    return [par_de_ceros(), termina_en_01(), anexo3(), ejercicio_192(), ida_y_vuelta(),
            cargar(RAIZ / "automatas" / "conversiones" / "Ej_198_afnd.jff"),
            cargar(RAIZ / "automatas" / "lista3-afnd-lambda" / "Ej_196_tabla.jff")]


@pytest.mark.parametrize("automata", automatas_de_prueba(), ids=lambda a: a.nombre or a.tipo)
def test_lo_que_se_resalta_en_cada_paso_es_el_recorrido_del_simulador(automata):
    pos = Z.posiciones_de_lienzo(automata)
    for w in cadenas(automata.alfabeto, 4):
        sim = Z.SimulacionGrafica(automata, w)
        for k in range(len(sim.pasos)):
            sim.ir_a(k)
            paso = automata.simular(w).pasos[k]               # recorrido calculado aparte, sin pasar por el lienzo
            esc = sim.escena(pos)
            assert esc.estados_activos() == frozenset(paso.conjunto)
            assert esc.transiciones_resaltadas() == {(d, h) for d, _, h in paso.tomadas}
        assert sim.secuencia_de_activos() == [frozenset(p.conjunto) for p in automata.simular(w).pasos]


@pytest.mark.parametrize("automata", automatas_de_prueba(), ids=lambda a: a.nombre or a.tipo)
def test_el_veredicto_final_coincide_con_el_de_las_practicas_anteriores(automata):
    for w in cadenas(automata.alfabeto, 5):
        sim = Z.SimulacionGrafica(automata, w)
        assert sim.al_final() == sim.ultimo and sim.terminada
        assert sim.aceptada == automata.acepta(w)


def test_avanzar_y_retroceder_recorre_los_mismos_pasos_en_sentido_contrario():
    a = anexo3()
    sim = Z.SimulacionGrafica(a, "bab")
    ida = [sim.al_inicio()] + [sim.siguiente() for _ in range(sim.ultimo)]
    assert ida == list(range(sim.ultimo + 1))
    vuelta = [sim.anterior() for _ in range(sim.ultimo)]
    assert vuelta == list(range(sim.ultimo - 1, -1, -1))
    assert sim.anterior() == 0 and sim.k == 0                     # no se pasa del principio
    sim.al_final()
    assert sim.siguiente() == sim.ultimo                          # ni del final


def test_lo_leido_y_lo_que_falta_siempre_suman_la_cadena():
    a = par_de_ceros()
    sim = Z.SimulacionGrafica(a, "0101")
    for k in range(len(sim.pasos)):
        sim.ir_a(k)
        assert sim.leida() == "0101"[:k] and sim.por_leer() == "0101"[k:]
        assert sim.leida() + sim.por_leer() == "0101"


def test_en_un_afd_hay_un_solo_estado_activo_y_en_un_afn_un_conjunto():
    afd = par_de_ceros()
    assert afd.tipo == "AFD"
    assert all(len(s) == 1 for s in Z.SimulacionGrafica(afd, "0010101").secuencia_de_activos())
    afn = cargar(RAIZ / "automatas" / "conversiones" / "Ej_198_afnd.jff")
    assert any(len(s) > 1 for s in Z.SimulacionGrafica(afn, "0110").secuencia_de_activos())


def test_si_el_automata_se_bloquea_la_simulacion_termina_rechazando():
    a = Automata("ab")
    for q in ("p", "q"):
        a.agregar_estado(q)
    a.inicial = "p"
    a.marcar_aceptacion("q", True)
    a.agregar_transicion("p", "a", "q")
    sim = Z.SimulacionGrafica(a, "aab")
    sim.al_final()
    assert not sim.aceptada and sim.activos() == frozenset()
    assert sim.escena().estados_activos() == frozenset()           # ningún estado resaltado
    assert sim.leida() + sim.por_leer() == "aab"


def test_la_cadena_vacia_se_simula_en_un_solo_paso():
    a = par_de_ceros()
    sim = Z.SimulacionGrafica(a, "")
    assert sim.ultimo == 0 and sim.terminada and sim.aceptada == a.acepta("")
    assert sim.leida() == "" and sim.por_leer() == ""


# ---------------------------------------------------------------------------
# Resultados de las Prácticas 3 y 4 dibujados y simulados
# ---------------------------------------------------------------------------

def mismas_respuestas(original, otro, largo=6):
    for w in cadenas(original.alfabeto, largo):
        a = Z.SimulacionGrafica(original, w)
        b = Z.SimulacionGrafica(otro, w)
        assert a.al_final() == a.ultimo and b.al_final() == b.ultimo
        assert a.aceptada == b.aceptada == original.acepta(w), w


def test_cada_conversion_de_la_practica_3_se_dibuja_y_conserva_el_veredicto():
    original = cargar(RAIZ / "automatas" / "lista3-afnd-lambda" / "Ej_196_tabla.jff")
    sin_lambda = original.quitar_lambda()
    afd = sin_lambda.a_afd(completo=True).afd
    minimo = afd.minimizar()
    for resultado in (sin_lambda, afd, minimo):
        distinto_y_sin_tocarse(Z.posiciones_de_lienzo(resultado), Z.radios_de(resultado))
        assert set(Z.escena(resultado).circulos_de_estado()) == set(resultado.estados)
        mismas_respuestas(original, resultado)


def test_el_afn_lambda_de_thompson_de_la_practica_4_se_dibuja_y_se_simula_como_la_expresion():
    e = X.parsear_sin_simplificar("(a+b)*abb")
    afn, pasos = X.desde_expresion(e, "ab")
    for paso in [p.automata for p in pasos] + [afn]:
        distinto_y_sin_tocarse(Z.posiciones_de_lienzo(paso), Z.radios_de(paso))
        Z.escena(paso)
    for w in cadenas("ab", 7):
        sim = Z.SimulacionGrafica(afn, w)
        sim.al_final()
        assert sim.aceptada == bool(re.fullmatch("(a|b)*abb", w))


def test_el_automata_de_la_eliminacion_de_estados_de_la_practica_4_se_dibuja_igual_que_el_original():
    original = cargar(RAIZ / "automatas" / "practica3" / "afd-a-er" / "Ej_254_tabla.jff")
    er, _, _ = X.desde_automata(original)
    reconstruido, _ = X.desde_expresion(X.parsear_sin_simplificar(str(er)), "".join(original.alfabeto))
    for a in (original, reconstruido):
        distinto_y_sin_tocarse(Z.posiciones_de_lienzo(a), Z.radios_de(a))
    mismas_respuestas(original, reconstruido, largo=6)


# ---------------------------------------------------------------------------
# Capa de Flet (sin abrir ninguna ventana)
# ---------------------------------------------------------------------------

def evento(x, y):
    return SimpleNamespace(local_position=SimpleNamespace(x=x, y=y))


def test_las_formas_de_flet_son_las_de_la_escena():
    a = termina_en_01()
    esc = Z.escena(a)
    formas = LF.formas_de_flet(esc)
    circulos = [f for f in formas if isinstance(f, cv.Circle)]
    textos = [f for f in formas if isinstance(f, cv.Text)]
    assert len(textos) == sum(isinstance(f, Z.Texto) for f in esc.formas)
    # cada estado: relleno + contorno; cada aro de aceptación: solo contorno
    assert len(circulos) == 2 * len(a.estados) + len(a.aceptacion)
    assert {t.value for t in textos} >= set(a.estados)


def test_el_lienzo_activo_pinta_de_otro_color_los_estados_activos():
    a = termina_en_01()
    normal = LF.LienzoAutomata(a)
    activo = LF.LienzoAutomata(a, activos={"q1"}, resaltadas=[("q0", "0", "q1")])
    colores = lambda l: [f.paint.color for f in l.canvas.shapes if isinstance(f, cv.Circle)]
    assert Z.ACTIVO_RELLENO not in colores(normal)
    assert colores(activo).count(Z.ACTIVO_RELLENO) == 1
    assert any(isinstance(f, cv.Path) and f.paint.color == Z.RESALTADO for f in activo.canvas.shapes)


def test_arrastrar_con_el_raton_mueve_el_estado_y_deja_la_posicion_en_el_automata():
    a = termina_en_01()
    lienzo = LF.LienzoAutomata(a, 700, 380)
    q = a.estados[1]
    x, y = lienzo.posiciones[q]
    lienzo._al_empezar(evento(x + 3, y - 2))                      # se toma el estado un poco descentrado
    assert lienzo.arrastrando == q
    lienzo._al_arrastrar(evento(x + 103, y + 48))
    assert lienzo.posiciones[q] == pytest.approx((x + 100, y + 50))   # conserva el desfase con el que se tomó
    lienzo._al_soltar(evento(x + 103, y + 48))
    assert lienzo.arrastrando is None
    assert a.posiciones[q] == pytest.approx((x + 100, y + 50), abs=0.1)


def test_arrastrar_sobre_el_fondo_no_mueve_nada():
    a = termina_en_01()
    lienzo = LF.LienzoAutomata(a)
    antes = dict(lienzo.posiciones)
    lienzo._al_empezar(evento(1, 1))
    lienzo._al_arrastrar(evento(200, 200))
    lienzo._al_soltar(evento(200, 200))
    assert lienzo.posiciones == antes and a.posiciones == {}


def test_las_posiciones_arrastradas_sobreviven_al_cambiar_de_paso_y_se_guardan_en_el_jff():
    a = anexo3()
    lienzo = LF.LienzoAutomata(a)
    q = a.estados[-1]
    lienzo.arrastrar_a(q, 400, 250)
    lienzo.guardar_posiciones()
    nuevo = LF.LienzoAutomata(a, activos={a.inicial})              # otro paso de la simulación: otro lienzo
    assert nuevo.posiciones[q] == pytest.approx(lienzo.posiciones[q])
    releido = F.leer_jff(F.escribir_jff(a))
    assert releido.posiciones[q] == pytest.approx(lienzo.posiciones[q], abs=1.0)


def test_el_lienzo_vacio_muestra_un_aviso():
    lienzo = LF.LienzoAutomata(Automata("ab"))
    assert [f.value for f in lienzo.canvas.shapes] == ["Aún no hay estados"]
