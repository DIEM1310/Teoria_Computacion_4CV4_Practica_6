"""Pruebas de la lectura y escritura de autómatas de pila en .jff y .json (src/formatos_pila.py)."""

import json

import pytest

import formatos as F
import formatos_pila as FP
import lista5_pila as L5
import pila as P
from pila import AutomataPila


def todos():
    return [e.automata() for e in L5.EJERCICIOS.values()] + [L5.ANEXO1.automata()]


@pytest.mark.parametrize("a", todos(), ids=lambda a: a.nombre)
@pytest.mark.parametrize("formato", ["jff", "json"])
def test_escribir_y_leer_son_inversas(a, formato):
    b = FP.leer_pila(FP.escribir_pila(a, formato), formato)
    assert b == a and b.fondo == a.fondo and b.criterio == a.criterio
    assert b.alfabeto_pila and set(b.alfabeto) == set(a.alfabeto) - (set(a.alfabeto) - set(b.alfabeto))


def test_las_transiciones_lambda_se_escriben_con_elementos_vacios():
    a = L5.EJERCICIOS["ej345"].automata()
    jff = FP.escribir_jff_pila(a)
    assert "<read/><pop>Z</pop><push>Z</push>" in jff and "<type>pda</type>" in jff and "<push/>" in jff
    assert "<initial/>" in jff and jff.count("<final/>") == 1
    assert "tc-pila criterio=estado_final fondo=Z" in jff


def test_las_posiciones_se_escriben_y_se_leen():
    a = L5.EJERCICIOS["ej346"].automata()
    a.posiciones = {q: (150.0 + 120.0 * i, 200.0 + (i % 2) * 90.0) for i, q in enumerate(a.estados)}
    for formato in ("jff", "json"):
        b = FP.leer_pila(FP.escribir_pila(a, formato), formato)
        assert b.posiciones == a.posiciones


def test_un_jff_de_jflap_sin_comentario_se_interpreta():
    """JFLAP no guarda el criterio ni el símbolo inicial: con estados finales es por estado final y con la Z."""
    contenido = """<?xml version="1.0" encoding="UTF-8" standalone="no"?><structure><type>pda</type><automaton>
    <state id="0" name="q0"><x>1</x><y>2</y><initial/></state><state id="1" name="q1"><x>3</x><y>4</y><final/></state>
    <transition><from>0</from><to>0</to><read>a</read><pop>Z</pop><push>AZ</push></transition>
    <transition><from>0</from><to>1</to><read>λ</read><pop/><push/></transition></automaton></structure>"""
    a = FP.leer_jff_pila(contenido)
    assert a.criterio == P.ESTADO_FINAL and a.fondo == "Z" and a.alfabeto == ["a"]
    assert sorted(a.alfabeto_pila) == ["A", "Z"] and a.inicial == "q0" and a.finales == {"q1"}
    assert a.acepta("") and a.acepta("a") and not a.acepta("aa")
    sin_finales = contenido.replace("<final/>", "")
    assert FP.leer_jff_pila(sin_finales).criterio == P.PILA_VACIA


def test_el_comentario_conserva_otro_fondo_y_el_criterio():
    a = L5.ANEXO1.automata()
    b = FP.leer_jff_pila(FP.escribir_jff_pila(a))
    assert b.fondo == "X" and b.criterio == P.ESTADO_FINAL and b.acepta("aabb")
    c = L5.EJERCICIOS["ej357"].automata()
    assert FP.leer_jff_pila(FP.escribir_jff_pila(c)).criterio == P.PILA_VACIA


@pytest.mark.parametrize("contenido,mensaje", [
    ("", "vacío"),
    ("<structure><type>fa</type><automaton/></structure>", "tipo 'fa'"),
    ("<otra/>", "structure"),
    ("<structure><type>pda</type></structure>", "automaton"),
    ('<!DOCTYPE x [<!ENTITY y "z">]><structure/>', "DOCTYPE"),
    ("<structure><type>pda</type><automaton><state id=\"0\" name=\"a\"><initial/></state><state id=\"1\" name=\"b\"><initial/></state></automaton></structure>", "más de un estado inicial"),
    ("<structure><type>pda</type><automaton><state id=\"0\" name=\"a\"/><transition><from>0</from><to>9</to><read/><pop/><push/></transition></automaton></structure>", "no existe"),
    ("<structure><type>pda</type><automaton><state id=\"0\" name=\"a\"/><transition><from>0</from><to>0</to><read>a</read></transition></automaton></structure>", "<pop>"),
    ("<structure><type>pda</type><automaton><state id=\"0\" name=\"a\"/><transition><from>0</from><to>0</to><read>ab</read><pop/><push/></transition></automaton></structure>", "varios símbolos"),
    ("<structure><type>pda</type><automaton><state id=\"0\" name=\"a\"/><state id=\"0\" name=\"b\"/></automaton></structure>", "repetido"),
    ("<!--tc-pila criterio=raro fondo=Z--><structure><type>pda</type><automaton/></structure>", "Criterio"),
    ("<structure>", "XML válido"),
])
def test_jff_incorrecto(contenido, mensaje):
    with pytest.raises(F.FormatoInvalido, match=mensaje):
        FP.leer_jff_pila(contenido)


def test_un_jff_de_automata_finito_no_se_lee_como_pila_y_viceversa():
    fa = '<structure><type>fa</type><automaton><state id="0" name="q"><initial/></state></automaton></structure>'
    with pytest.raises(F.FormatoInvalido, match="autómatas con pila"):
        FP.leer_jff_pila(fa)
    with pytest.raises(F.FormatoInvalido, match="autómatas finitos"):
        F.leer_jff(FP.escribir_jff_pila(L5.EJERCICIOS["ej345"].automata()))


@pytest.mark.parametrize("contenido,mensaje", [
    ("no es json", "JSON válido"),
    ("[]", "pda"),
    ('{"tipo": "pda"}', "alfabeto"),
    ('{"tipo": "pda", "alfabeto": "ab", "estados": [], "transiciones": []}', "lista de textos"),
    ('{"tipo": "pda", "alfabeto": [], "estados": [], "transiciones": 3}', "lista"),
    ('{"tipo": "pda", "alfabeto": [], "estados": [], "transiciones": [5]}', "mal formada"),
    ('{"tipo": "pda", "alfabeto": [], "estados": [], "transiciones": [], "criterio": "x"}', "Criterio"),
    ('{"tipo": "pda", "alfabeto": [], "estados": [], "transiciones": [], "fondo": 3}', "texto"),
    ('{"tipo": "pda", "alfabeto": [], "estados": ["q"], "inicial": 4, "transiciones": []}', "inicial"),
    ('{"tipo": "pda", "alfabeto": ["a"], "estados": ["q"], "transiciones": [{"desde": "q", "lee": "b", "hacia": "q"}]}', "alfabeto"),
])
def test_json_incorrecto(contenido, mensaje):
    with pytest.raises(F.FormatoInvalido, match=mensaje):
        FP.leer_json_pila(contenido)


def test_archivos_en_disco(tmp_path):
    a = L5.EJERCICIOS["ej351"].automata()
    for sufijo in ("jff", "json"):
        ruta = tmp_path / f"x.{sufijo}"
        FP.guardar_archivo_pila(a, ruta)
        b = FP.leer_archivo_pila(ruta)
        assert b == a and (b.nombre == "x" if sufijo == "jff" else b.nombre == a.nombre)
    with pytest.raises(F.FormatoInvalido, match="Formato no reconocido"):
        FP.guardar_archivo_pila(a, tmp_path / "x.xml")
    (tmp_path / "grande.json").write_text(" " * (F.LIMITE_BYTES + 1), encoding="utf-8")
    with pytest.raises(F.FormatoInvalido, match="pesa más"):
        FP.leer_archivo_pila(tmp_path / "grande.json")


def test_un_nombre_con_caracteres_de_control_no_se_escribe_en_jff():
    a = AutomataPila("a", "", ["q\x01"], "q\x01", ["q\x01"])
    with pytest.raises(F.FormatoInvalido, match="caracteres de control"):
        FP.escribir_jff_pila(a)


def test_el_json_es_texto_legible_con_lambda_como_cadena_vacia():
    datos = json.loads(FP.escribir_json_pila(L5.EJERCICIOS["ej345"].automata()))
    assert datos["tipo"] == "pda" and datos["criterio"] == "estado_final" and datos["fondo"] == "Z"
    assert {"desde": "q0", "lee": "", "retira": "Z", "hacia": "qf", "apila": "Z"} in datos["transiciones"]
