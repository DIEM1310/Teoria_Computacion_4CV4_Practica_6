"""Pruebas del núcleo de los autómatas de pila (src/pila.py), Práctica 6, apartado 2.3.

Cubren las operaciones sobre la pila (apilar, desapilar, sin cambio), las transiciones λ (que no consumen entrada),
el no determinismo (varias transiciones aplicables a la vez), los dos criterios de aceptación (estado final y pila
vacía), la regla de que la aceptación exige consumir toda la cadena, los límites de la exploración, la tabla del
Anexo 1 del enunciado y las construcciones pila vacía ↔ estado final.
"""

import pytest

import lista5_pila as L5
import pila as P
from pila import (ESTADO_FINAL, PILA_VACIA, AutomataPila, AutomataPilaInvalido, TransicionPila, aplicar_a_pila,
                  puede_retirar, texto_de_pila, tope)


def contador():
    """{0ⁿ1ⁿ} por estado final, con la Z de JFLAP."""
    return L5.EJERCICIOS["ej345"].automata()


# ---------------------------------------------------------------------------
# Operaciones sobre la pila
# ---------------------------------------------------------------------------

def test_tope_y_pila_vacia():
    assert tope("XYY") == "Y"
    assert tope("") == ""
    assert texto_de_pila("") == "λ"
    assert texto_de_pila("ZX") == "ZX"


@pytest.mark.parametrize("pila,retira,esperado", [
    ("ZX", "X", True), ("ZX", "Z", False), ("ZX", "", True), ("", "", True), ("", "Z", False),
    ("ZXY", "YX", True),            # la primera letra de `retira` es la del tope
    ("ZXY", "XY", False), ("ZXY", "ZXY"[::-1], True), ("X", "XX", False),
])
def test_puede_retirar(pila, retira, esperado):
    assert puede_retirar(pila, retira) is esperado


@pytest.mark.parametrize("pila,retira,apila,resultado", [
    ("Z", "Z", "XZ", "ZX"),          # push(X): se conserva la Z y se apila una X encima
    ("ZX", "X", "XX", "ZXX"),
    ("ZXX", "X", "", "ZX"),          # pop(X)
    ("Z", "", "X", "ZX"),            # λ al retirar: no se mira el tope; se apila
    ("ZX", "X", "X", "ZX"),          # nop
    ("Z", "Z", "", ""),              # la pila queda vacía
    ("Z", "Z", "ABC", "CBA"),        # la primera letra de `apila` queda en el tope
    ("ZXY", "YX", "", "Z"),          # retira dos símbolos
])
def test_aplicar_a_pila(pila, retira, apila, resultado):
    if not puede_retirar(pila, retira):
        with pytest.raises(AutomataPilaInvalido):
            aplicar_a_pila(pila, retira, apila)
        return
    assert aplicar_a_pila(pila, retira, apila) == resultado


def test_retirar_lo_que_no_esta_en_el_tope_es_error():
    with pytest.raises(AutomataPilaInvalido, match="No se puede retirar"):
        aplicar_a_pila("ZX", "Z", "")
    with pytest.raises(AutomataPilaInvalido):
        aplicar_a_pila("", "Z", "")


def test_apilar_y_desapilar_se_compensan():
    pila = "Z"
    for s in "XYX":
        pila = aplicar_a_pila(pila, "", s)
    assert pila == "ZXYX" and tope(pila) == "X"
    for s in "XYX":
        pila = aplicar_a_pila(pila, s, "")
    assert pila == "Z"


# ---------------------------------------------------------------------------
# Transiciones
# ---------------------------------------------------------------------------

def test_etiqueta_y_operacion_de_una_transicion():
    t = TransicionPila("q0", "a", "Z", "q0", "XZ")
    assert t.etiqueta() == "a, Z / XZ" and t.operacion() == "push(X)"
    assert TransicionPila("q0", "b", "X", "q1", "").operacion() == "pop(X)"
    assert TransicionPila("q0", "b", "X", "q1", "").etiqueta() == "b, X / λ"
    assert TransicionPila("q1", "", "Z", "q2", "Z").operacion() == "nop"
    assert TransicionPila("q1", "", "Z", "q2", "Z").etiqueta() == "λ, Z / Z"
    assert TransicionPila("q0", "a", "Z", "q0", "XXZ").operacion() == "push(X), push(X)"
    assert TransicionPila("q0", "a", "", "q0", "X").operacion() == "push(X)"
    assert TransicionPila("q0", "0", "1", "q0", "0").operacion() == "pop(1), push(0)"      # se reemplaza el tope
    assert TransicionPila("q0", "", "", "q1", "").operacion() == "nop"
    assert TransicionPila("q0", "", "", "q1", "").etiqueta() == "λ, λ / λ"


def test_las_transiciones_se_normalizan_con_lambda():
    a = AutomataPila("ab", "X", ["p", "q"], "p", ["q"])
    t = a.agregar_transicion("p", "λ", "λ", "q", "λ")
    assert t == TransicionPila("p", "", "", "q", "")
    a.agregar_transicion("p", "", "", "q", "")          # repetida: no se duplica
    assert len(a.transiciones()) == 1


# ---------------------------------------------------------------------------
# Definición y validación
# ---------------------------------------------------------------------------

def test_el_simbolo_inicial_siempre_esta_en_el_alfabeto_de_pila():
    a = AutomataPila("a", "X", ["q"], "q", ["q"])
    assert "Z" in a.alfabeto_pila and "X" in a.alfabeto_pila and a.fondo == "Z"
    assert AutomataPila("a", fondo="X").alfabeto_pila == ["X"]


def test_validar_dice_que_falta():
    a = AutomataPila("a")
    assert a.validar() == ["No hay estados.", "Falta el estado inicial.", "El criterio es por estado final y no hay ningún estado final."]
    a.agregar_estado("q")
    a.establecer_inicial("q")
    a.marcar_final("q")
    assert a.validar() == []
    a.establecer_criterio(PILA_VACIA)
    a.marcar_final("q", False)
    assert a.validar() == []                              # por pila vacía no hacen falta estados finales


def test_ejecutar_exige_un_automata_valido():
    with pytest.raises(AutomataPilaInvalido, match="Falta el estado inicial"):
        AutomataPila("a", estados=["q"], finales=["q"]).ejecutar("a")


@pytest.mark.parametrize("mal", ["", "ab", " ", "λ", 3])
def test_simbolos_invalidos(mal):
    with pytest.raises(AutomataPilaInvalido):
        AutomataPila().agregar_simbolo(mal)
    with pytest.raises(AutomataPilaInvalido):
        AutomataPila().agregar_simbolo_de_pila(mal)


def test_errores_de_definicion():
    a = AutomataPila("ab", "X", ["p", "q"], "p", ["q"])
    with pytest.raises(AutomataPilaInvalido, match="ya está en el alfabeto"):
        a.agregar_simbolo("a")
    with pytest.raises(AutomataPilaInvalido, match="no existe"):
        a.agregar_transicion("p", "a", "Z", "r", "Z")
    with pytest.raises(AutomataPilaInvalido, match="no está en el alfabeto de entrada"):
        a.agregar_transicion("p", "c", "Z", "q", "Z")
    with pytest.raises(AutomataPilaInvalido, match="no está en el alfabeto de pila"):
        a.agregar_transicion("p", "a", "W", "q", "Z")
    with pytest.raises(AutomataPilaInvalido, match="no está en el alfabeto de pila"):
        a.agregar_transicion("p", "a", "Z", "q", "ZW")
    with pytest.raises(AutomataPilaInvalido, match="varios"):
        a.agregar_transicion("p", "ab", "Z", "q", "Z")
    with pytest.raises(AutomataPilaInvalido, match="ya existe"):
        a.agregar_estado("p")
    with pytest.raises(AutomataPilaInvalido, match="Criterio"):
        a.establecer_criterio("ambos")
    with pytest.raises(AutomataPilaInvalido, match="no existe"):
        a.quitar_transicion(TransicionPila("p", "a", "Z", "q", "Z"))


def test_quitar_estado_simbolo_y_renombrar():
    a = contador()
    n = len(a.transiciones())
    a.renombrar_estado("q1", "medio")
    assert "medio" in a.estados and "q1" not in a.estados
    assert any(t.hacia == "medio" for t in a.transiciones()) and len(a.transiciones()) == n
    assert a.acepta("0011") and not a.acepta("001")
    a.quitar_estado("medio")
    assert not a.acepta("01") and a.acepta("")
    a.quitar_simbolo("0")
    assert all(t.lee != "0" for t in a.transiciones())
    a.quitar_simbolo_de_pila("X")
    assert all("X" not in t.retira + t.apila for t in a.transiciones())
    with pytest.raises(AutomataPilaInvalido, match="inicial de la pila"):
        a.quitar_simbolo_de_pila("Z")
    with pytest.raises(AutomataPilaInvalido, match="ya existe"):
        a.renombrar_estado("q0", "qf")


def test_copiar_es_independiente():
    a = contador()
    b = a.copiar()
    assert a == b
    b.agregar_estado("extra")
    b.marcar_final("extra")
    assert a != b and "extra" not in a.estados


# ---------------------------------------------------------------------------
# Ejecución: λ, no determinismo y aceptación
# ---------------------------------------------------------------------------

def test_transicion_lambda_no_consume_entrada():
    a = AutomataPila("a", "X", ["p", "q", "r"], "p", ["r"], [("p", "", "Z", "q", "XZ"), ("q", "", "X", "r", "X")])
    c = a.ejecutar("")
    assert c.aceptada
    camino = c.caminos()[0]
    assert [n.configuracion.restante for n in camino.nodos] == ["", "", ""]
    assert [n.configuracion.estado for n in camino.nodos] == ["p", "q", "r"]
    assert [n.configuracion.pila for n in camino.nodos] == ["Z", "ZX", "ZX"]


def test_la_entrada_pendiente_baja_solo_con_transiciones_que_leen():
    c = contador().ejecutar("0011")
    camino = c.caminos()[0]
    leidas = [len("0011") - len(n.configuracion.restante) for n in camino.nodos]
    assert leidas == sorted(leidas) and leidas[-1] == 4
    for anterior, n in zip(camino.nodos, camino.nodos[1:]):
        gastada = len(anterior.configuracion.restante) - len(n.configuracion.restante)
        assert gastada == (1 if n.transicion.lee else 0)


def test_varias_transiciones_aplicables_se_distinguen_por_configuracion():
    a = AutomataPila("a", "X", ["p", "q", "r"], "p", ["q", "r"],
                     [("p", "a", "Z", "q", "Z"), ("p", "a", "Z", "r", "XZ"), ("p", "a", "Z", "q", "XZ")])
    c = a.ejecutar("a")
    assert not a.es_determinista()
    assert "pueden aplicarse a la vez" in a.motivo_no_determinista()
    hijos = {n.configuracion for n in c.nodos[1:]}
    assert hijos == {P.Configuracion("q", "", "Z"), P.Configuracion("r", "", "ZX"), P.Configuracion("q", "", "ZX")}
    assert len(c.generaciones[1]) == 3 and c.aceptada


def test_configuraciones_iguales_se_cuentan_una_vez():
    a = AutomataPila("a", "X", ["p", "q"], "p", ["q"], [("p", "", "Z", "q", "Z"), ("p", "", "Z", "q", "Z"), ("p", "", "", "q", "")])
    c = a.ejecutar("")
    assert len(c.nodos) == 2 and len(c.generaciones[1]) == 1


def test_un_ciclo_lambda_que_no_cambia_la_pila_termina():
    a = AutomataPila("a", "X", ["p", "q"], "p", ["q"], [("p", "", "", "q", ""), ("q", "", "", "p", "")])
    c = a.ejecutar("a")
    assert not c.truncado and not c.aceptada and len(c.nodos) == 2


def test_un_ciclo_lambda_que_apila_se_corta_en_el_limite_de_pila():
    a = AutomataPila("a", "X", ["p"], "p", ["p"], [("p", "", "", "p", "X")])
    c = a.ejecutar("a")
    assert c.truncado and not c.aceptada
    assert max(len(n.configuracion.pila) for n in c.nodos) <= P.LIMITE_PILA
    assert "límite" in c.veredicto()[1]


def test_limite_de_configuraciones(monkeypatch):
    monkeypatch.setattr(P, "LIMITE_CONFIGURACIONES", 50)
    a = AutomataPila("a", "X", ["p"], "p", ["p"], [("p", "a", "", "p", "X"), ("p", "", "", "p", "X")])
    c = a.ejecutar("aaaa")
    assert c.truncado and len(c.nodos) == 50


def test_la_aceptacion_exige_consumir_toda_la_cadena():
    # q es final y se alcanza leyendo una sola a; con «aa» sobra una a y se rechaza.
    a = AutomataPila("a", "", ["p", "q"], "p", ["q"], [("p", "a", "", "q", "")])
    assert a.acepta("a")
    assert not a.acepta("aa") and not a.acepta("")
    assert not a.ejecutar("aa").aceptantes


def test_aceptar_en_al_menos_un_recorrido():
    # Un recorrido se bloquea y otro acepta: la cadena se acepta.
    a = AutomataPila("a", "X", ["p", "q", "m"], "p", ["q"], [("p", "a", "Z", "m", "Z"), ("p", "a", "Z", "q", "Z")])
    c = a.ejecutar("a")
    assert c.aceptada
    aceptados = [cam for cam in c.caminos() if cam.aceptado]
    otros = [cam for cam in c.caminos() if not cam.aceptado]
    assert len(aceptados) == 1 and len(otros) == 1
    assert aceptados[0].nodos[-1].configuracion.estado == "q"


def test_criterio_estado_final_ignora_la_pila_y_pila_vacia_ignora_los_estados():
    base = [("p", "a", "Z", "q", "XZ")]
    por_final = AutomataPila("a", "X", ["p", "q"], "p", ["q"], base, criterio=ESTADO_FINAL)
    por_vacia = AutomataPila("a", "X", ["p", "q"], "p", ["q"], base + [("q", "", "X", "q", ""), ("q", "", "Z", "q", "")],
                             criterio=PILA_VACIA)
    assert por_final.acepta("a")                       # queda ZX en la pila y no importa
    assert por_vacia.acepta("a")                       # los λ vacían la pila
    sin_vaciar = AutomataPila("a", "X", ["p", "q"], "p", ["q"], base, criterio=PILA_VACIA)
    assert not sin_vaciar.acepta("a")                  # q es final pero la pila no quedó vacía
    otra = AutomataPila("a", "X", ["p", "q"], "p", [], [("p", "a", "Z", "q", "")], criterio=PILA_VACIA)
    assert otra.acepta("a")                            # sin estados finales y con la pila vacía
    sin_final = AutomataPila("a", "X", ["p", "q"], "p", ["p"], [("p", "a", "Z", "q", "Z")], criterio=ESTADO_FINAL)
    assert not sin_final.acepta("a")                   # q no es final


def test_es_aceptacion_solo_dibuja_dobles_con_el_criterio_por_estado_final():
    a = contador()
    assert a.es_aceptacion("qf") and not a.es_aceptacion("q0")
    a.establecer_criterio(PILA_VACIA)
    assert not a.es_aceptacion("qf") and a.es_final("qf")


def test_la_cadena_debe_estar_en_el_alfabeto():
    with pytest.raises(AutomataPilaInvalido, match="no está en el alfabeto"):
        contador().ejecutar("012")


def test_retirar_de_una_pila_vacia_no_aplica_pero_lambda_si():
    a = AutomataPila("a", "X", ["p", "q", "r"], "p", ["r"],
                     [("p", "", "Z", "q", ""),           # vacía la pila
                      ("q", "a", "X", "r", ""),         # no se puede: la pila está vacía
                      ("q", "a", "", "r", "")])         # λ al retirar sí se puede con la pila vacía
    assert a.acepta("a")
    sin_la_ultima = a.copiar()
    sin_la_ultima.quitar_transicion(TransicionPila("q", "a", "", "r", ""))
    assert not sin_la_ultima.acepta("a")


# ---------------------------------------------------------------------------
# Veredictos, caminos y texto
# ---------------------------------------------------------------------------

def test_veredictos():
    a = contador()
    corto, motivo = a.ejecutar("0011").veredicto()
    assert corto == "Aceptada" and "estado final qf" in motivo
    corto, motivo = a.ejecutar("001").veredicto()
    assert corto == "Rechazada" and "ninguna" in motivo
    p = L5.EJERCICIOS["ej357"].automata()
    assert p.ejecutar("aba").veredicto() == ("Aceptada", "se consumió toda la cadena y la pila quedó vacía")


def test_caminos_primero_los_que_aceptan_y_luego_los_que_mas_consumieron():
    c = L5.EJERCICIOS["ej346"].automata().ejecutar("aabbcc")
    caminos = c.caminos()
    aceptados = [i for i, cam in enumerate(caminos) if cam.aceptado]
    assert aceptados == list(range(len(aceptados))) and len(aceptados) == 2
    restantes = [len(cam.nodos[-1].configuracion.restante) for cam in caminos if not cam.aceptado]
    assert restantes == sorted(restantes)
    for cam in caminos:                                    # cada camino empieza en la configuración inicial
        assert cam.nodos[0].configuracion == P.Configuracion("q0", "aabbcc", "Z")
        assert cam.nodos[0].padre is None and cam.nodos[0].transicion is None


def test_cada_paso_de_un_camino_es_una_transicion_aplicable():
    a = L5.EJERCICIOS["ej347"].automata()
    for w in ("001", "0110", "100100", "0011"):
        for cam in a.ejecutar(w).caminos():
            for antes, despues in zip(cam.nodos, cam.nodos[1:]):
                assert (despues.transicion, despues.configuracion) in a.sucesoras(antes.configuracion)


def test_tabla_del_anexo_1():
    """La tabla del Anexo 1 del enunciado para aabb, con la X en el fondo y la Y por cada a sin pareja."""
    a = L5.ANEXO1.automata()
    c = a.ejecutar("aabb")
    assert c.aceptada
    filas = P.filas_de_camino(c.caminos()[0])
    assert [f[:3] for f in filas] == [("q0", "aabb", "X"), ("q0", "abb", "XY"), ("q0", "bb", "XYY"),
                                      ("q1", "b", "XY"), ("q1", "λ", "X"), ("q2", "λ", "X")]
    assert [f[3] for f in filas] == ["configuración inicial", "push(Y) al leer a", "push(Y) al leer a",
                                     "pop(Y) al leer b", "pop(Y) al leer b", "nop (transición λ)"]
    assert P.tabla_de_camino(c.caminos()[0]).splitlines()[0].split() == ["Estado", "Entrada", "pendiente", "Pila", "Operación"]
    assert P.descripciones_instantaneas(c.caminos()[0]) == (
        "(q0, aabb, X) ⊢ (q0, abb, XY) ⊢ (q0, bb, XYY) ⊢ (q1, b, XY) ⊢ (q1, λ, X) ⊢ (q2, λ, X)")


def test_el_ejemplo_del_anexo_1_con_la_cadena_larga():
    a = L5.ANEXO1.automata()
    c = a.ejecutar("aaaaaaabbbbbbb")
    assert c.aceptada and not c.truncado
    assert not a.acepta("aaaaaaabbbbbb") and not a.acepta("aab")


def test_descripcion_de_nodo():
    c = contador().ejecutar("01")
    cam = c.caminos()[0]
    assert "Configuración inicial" in P.descripcion_de_nodo(cam.nodos[0])
    assert "lee «0»" in P.descripcion_de_nodo(cam.nodos[1]) and "push(X)" in P.descripcion_de_nodo(cam.nodos[1])
    assert "no lee nada (λ)" in P.descripcion_de_nodo(cam.nodos[-1])


# ---------------------------------------------------------------------------
# Construcciones pila vacía ↔ estado final
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("clave", ["ej355", "ej356", "ej357", "ej358", "ej359", "ej361b"])
def test_de_pila_vacia_a_estado_final_acepta_lo_mismo(clave):
    p = L5.EJERCICIOS[clave].automata()
    r = P.pila_vacia_a_estado_final(p)
    assert r.criterio == ESTADO_FINAL and r.fondo == "Z" and len(r.finales) == 1
    for w in L5.cadenas_hasta(p.alfabeto, 7):
        assert r.acepta(w) == p.acepta(w), w


@pytest.mark.parametrize("clave", ["ej345", "ej348", "ej350", "ej360", "ej361c"])
def test_de_estado_final_a_pila_vacia_acepta_lo_mismo(clave):
    p = L5.EJERCICIOS[clave].automata()
    r = P.estado_final_a_pila_vacia(p)
    assert r.criterio == PILA_VACIA and r.fondo == "Z"
    for w in L5.cadenas_hasta(p.alfabeto, 7):
        assert r.acepta(w) == p.acepta(w), w


def test_las_construcciones_no_cambian_el_original():
    p = L5.EJERCICIOS["ej357"].automata()
    copia = p.copiar()
    P.pila_vacia_a_estado_final(p)
    assert p == copia


def test_ida_y_vuelta_entre_los_dos_criterios():
    p = L5.EJERCICIOS["ej358"].automata()
    ida = P.estado_final_a_pila_vacia(P.pila_vacia_a_estado_final(p))
    for w in L5.cadenas_hasta(p.alfabeto, 8):
        assert ida.acepta(w) == p.acepta(w), w


def test_la_construccion_exige_que_z_sea_solo_el_fondo():
    a = AutomataPila("a", "ZX", ["q"], "q", ["q"], fondo="X")
    with pytest.raises(AutomataPilaInvalido, match="símbolo de pila corriente"):
        P.pila_vacia_a_estado_final(a)


def test_nombres_nuevos_no_chocan_con_los_existentes():
    p = AutomataPila("a", "X", ["s", "f", "q"], "s", [], [("s", "a", "Z", "q", "")], criterio=PILA_VACIA)
    r = P.pila_vacia_a_estado_final(p)
    assert len(set(r.estados)) == len(r.estados) == 5 and r.acepta("a")
