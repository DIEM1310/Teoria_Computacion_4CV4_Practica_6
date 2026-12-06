"""Lectura y escritura de autómatas de pila en .jff (JFLAP, `<type>pda</type>`) y en .json (Práctica 6).

No depende de Flet. La escritura y la lectura son operaciones inversas.

.jff: cada transición lleva `<read>`, `<pop>` y `<push>`; el vacío (λ) es el elemento vacío (`<read/>`), y al leer
también se acepta el carácter «λ». JFLAP no guarda el alfabeto, el símbolo inicial de la pila ni el criterio de
aceptación (se elige al simular), así que al leer un archivo hecho por JFLAP se toma Σ de los símbolos que se leen,
Γ de los que se retiran y apilan, la «Z» como símbolo inicial y, como criterio, el de estado final si hay algún
estado final y el de pila vacía si no hay ninguno. Este programa agrega al .jff un comentario XML con el criterio
y el símbolo inicial (`<!--tc-pila criterio=pila_vacia fondo=Z-->`) que JFLAP ignora y que `leer_jff_pila` recupera.

La pila se escribe con el tope a la derecha en pantalla, pero en `<pop>` y `<push>` la primera letra es la del tope,
como en JFLAP.
"""

import json
import re
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

import lienzo
from formatos import FormatoInvalido, LIMITE_BYTES, _ILEGAL_EN_XML, _exigir_tamano, _parsear_xml, _texto
from lenguajes import LAMBDA
from pila import CRITERIOS, ESTADO_FINAL, FONDO, PILA_VACIA, AutomataPila, AutomataPilaInvalido

FORMATOS_PILA = ("jff", "json")
_METADATOS = re.compile(r"<!--\s*tc-pila\s+criterio=(\w+)\s+fondo=(\S)\s*-->")


def _vacio(texto):
    return "" if texto in ("", LAMBDA) else texto


def _construir(alfabeto, alfabeto_pila, estados, inicial, finales, transiciones, fondo, criterio, nombre):
    try:
        return AutomataPila(alfabeto, alfabeto_pila, estados, inicial, finales, transiciones, fondo, criterio, nombre)
    except AutomataPilaInvalido as error:
        raise FormatoInvalido(str(error)) from None


def _exigir_escribible_en_xml(automata):
    for texto in list(automata.estados) + list(automata.alfabeto) + list(automata.alfabeto_pila):
        if _ILEGAL_EN_XML.search(texto):
            raise FormatoInvalido(f"El nombre {texto!r} tiene caracteres de control que XML no admite.")


# ---------------------------------------------------------------------------
# .jff (JFLAP)
# ---------------------------------------------------------------------------

def escribir_jff_pila(automata):
    _exigir_escribible_en_xml(automata)
    pos = lienzo.posiciones_de_lienzo(automata)
    ids = {q: i for i, q in enumerate(automata.estados)}
    lineas = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
              f"<!--tc-pila criterio={automata.criterio} fondo={automata.fondo}-->",
              "<structure>", "  <type>pda</type>", "  <automaton>"]
    for q in automata.estados:
        x, y = pos[q]
        lineas.append(f"    <state id=\"{ids[q]}\" name={quoteattr(q)}>")
        lineas.append(f"      <x>{x:.1f}</x><y>{y:.1f}</y>")
        if q == automata.inicial:
            lineas.append("      <initial/>")
        if automata.es_final(q):
            lineas.append("      <final/>")
        lineas.append("    </state>")
    for t in automata.transiciones():
        def campo(nombre, valor):
            return f"<{nombre}>{escape(valor)}</{nombre}>" if valor else f"<{nombre}/>"
        lineas.append(f"    <transition><from>{ids[t.desde]}</from><to>{ids[t.hacia]}</to>"
                      f"{campo('read', t.lee)}{campo('pop', t.retira)}{campo('push', t.apila)}</transition>")
    lineas += ["  </automaton>", "</structure>", ""]
    return "\n".join(lineas)


def leer_jff_pila(contenido, nombre=""):
    """Lee un .jff de JFLAP de tipo autómata con pila."""
    _exigir_tamano(contenido)
    texto = contenido if isinstance(contenido, str) else contenido.decode("utf-8", errors="replace")
    meta = _METADATOS.search(texto)
    raiz = _parsear_xml(contenido)
    if raiz.tag != "structure":
        raise FormatoInvalido("No es un archivo de JFLAP: falta el elemento <structure>.")
    tipo = (_texto(raiz, "type") or "").strip()
    if tipo != "pda":
        raise FormatoInvalido(f"Solo se leen autómatas con pila (<type>pda</type>); este archivo es de tipo {tipo!r}.")
    automaton = raiz.find("automaton")
    if automaton is None:
        raise FormatoInvalido("Falta el elemento <automaton>.")

    nombres, estados, inicial, finales, posiciones = {}, [], [], [], {}
    for s in automaton.findall("state"):
        ident = s.get("id")
        if ident is None or ident in nombres:
            raise FormatoInvalido(f"Estado sin id o con id repetido: {ident!r}.")
        nombre_estado = (s.get("name") or "").strip() or f"q{ident}"
        nombres[ident] = nombre_estado
        estados.append(nombre_estado)
        if s.find("initial") is not None:
            inicial.append(nombre_estado)
        if s.find("final") is not None:
            finales.append(nombre_estado)
        try:
            posiciones[nombre_estado] = (float(_texto(s, "x")), float(_texto(s, "y")))
        except (TypeError, ValueError):
            pass
    if len(inicial) > 1:
        raise FormatoInvalido(f"Hay más de un estado inicial: {', '.join(inicial)}.")

    transiciones = []
    for t in automaton.findall("transition"):
        origen, destino = _texto(t, "from"), _texto(t, "to")
        if origen not in nombres or destino not in nombres:
            raise FormatoInvalido(f"Una transición usa un estado que no existe (from={origen!r}, to={destino!r}).")
        for etiqueta in ("read", "pop", "push"):
            if t.find(etiqueta) is None:
                raise FormatoInvalido(f"Una transición no tiene el elemento <{etiqueta}>.")
        lee, retira, apila = _vacio(_texto(t, "read")), _vacio(_texto(t, "pop")), _vacio(_texto(t, "push"))
        if len(lee) > 1:
            raise FormatoInvalido(f"Una transición lee {lee!r}, que tiene varios símbolos; se lee un símbolo por transición.")
        transiciones.append((nombres[origen], lee, retira, nombres[destino], apila))

    if meta:
        criterio, fondo = meta.group(1), meta.group(2)
        if criterio not in CRITERIOS:
            raise FormatoInvalido(f"Criterio de aceptación desconocido en el comentario del archivo: {criterio!r}.")
    else:
        criterio, fondo = (ESTADO_FINAL if finales else PILA_VACIA), FONDO
    alfabeto = sorted({lee for _, lee, _, _, _ in transiciones if lee})
    de_pila = sorted({c for _, _, r, _, a in transiciones for c in r + a} - {fondo})
    a = _construir(alfabeto, de_pila, estados, inicial[0] if inicial else None, finales, transiciones, fondo, criterio, nombre)
    a.posiciones = posiciones if len(posiciones) == len(estados) else {}
    return a


# ---------------------------------------------------------------------------
# .json
# ---------------------------------------------------------------------------

def escribir_json_pila(automata):
    pos = lienzo.posiciones_de_lienzo(automata)
    datos = {
        "tipo": "pda", "nombre": automata.nombre, "alfabeto": list(automata.alfabeto),
        "alfabeto_pila": list(automata.alfabeto_pila), "fondo": automata.fondo, "criterio": automata.criterio,
        "estados": list(automata.estados), "inicial": automata.inicial, "finales": [q for q in automata.estados if automata.es_final(q)],
        "transiciones": [{"desde": t.desde, "lee": t.lee, "retira": t.retira, "hacia": t.hacia, "apila": t.apila}
                         for t in automata.transiciones()],
        "posiciones": {q: [round(pos[q][0], 1), round(pos[q][1], 1)] for q in automata.estados},
    }
    return json.dumps(datos, ensure_ascii=False, indent=2) + "\n"


def _lista_de_textos(valor, campo):
    if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
        raise FormatoInvalido(f"El campo «{campo}» debe ser una lista de textos.")
    return valor


def leer_json_pila(contenido, nombre=""):
    _exigir_tamano(contenido)
    try:
        datos = json.loads(contenido)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise FormatoInvalido(f"El archivo no es un JSON válido: {error}.") from None
    if not isinstance(datos, dict) or datos.get("tipo") != "pda":
        raise FormatoInvalido("No es el JSON de un autómata con pila (falta \"tipo\": \"pda\").")
    for campo in ("alfabeto", "estados", "transiciones"):
        if campo not in datos:
            raise FormatoInvalido(f"Falta el campo «{campo}».")
    fondo = datos.get("fondo", FONDO)
    criterio = datos.get("criterio", ESTADO_FINAL)
    if not isinstance(fondo, str) or not isinstance(criterio, str):
        raise FormatoInvalido("Los campos «fondo» y «criterio» deben ser texto.")
    if criterio not in CRITERIOS:
        raise FormatoInvalido(f"Criterio de aceptación desconocido: {criterio!r}.")
    transiciones = []
    if not isinstance(datos["transiciones"], list):
        raise FormatoInvalido("El campo «transiciones» debe ser una lista.")
    for t in datos["transiciones"]:
        if not isinstance(t, dict) or not all(isinstance(t.get(k, ""), str) for k in ("desde", "lee", "retira", "hacia", "apila")):
            raise FormatoInvalido(f"Transición mal formada: {t!r}.")
        transiciones.append((t.get("desde", ""), _vacio(t.get("lee", "")), _vacio(t.get("retira", "")),
                             t.get("hacia", ""), _vacio(t.get("apila", ""))))
    inicial = datos.get("inicial")
    if inicial is not None and not isinstance(inicial, str):
        raise FormatoInvalido("El campo «inicial» debe ser texto o nulo.")
    a = _construir(_lista_de_textos(datos["alfabeto"], "alfabeto"), _lista_de_textos(datos.get("alfabeto_pila", []), "alfabeto_pila"),
                   _lista_de_textos(datos["estados"], "estados"), inicial, _lista_de_textos(datos.get("finales", []), "finales"),
                   transiciones, fondo, criterio, datos.get("nombre") or nombre)
    posiciones = datos.get("posiciones")
    if isinstance(posiciones, dict):
        try:
            candidatas = {q: (float(v[0]), float(v[1])) for q, v in posiciones.items() if q in a.estados}
        except (TypeError, ValueError, IndexError, KeyError):
            candidatas = {}
        a.posiciones = candidatas if len(candidatas) == len(a.estados) else {}
    return a


# ---------------------------------------------------------------------------
# Archivos
# ---------------------------------------------------------------------------

def _formato_de(ruta):
    sufijo = Path(ruta).suffix.lower().lstrip(".")
    if sufijo not in FORMATOS_PILA:
        raise FormatoInvalido(f"Formato no reconocido: «.{sufijo}». Se esperaba .jff o .json.")
    return sufijo


def escribir_pila(automata, formato):
    return {"jff": escribir_jff_pila, "json": escribir_json_pila}[formato](automata)


def leer_pila(contenido, formato, nombre=""):
    return {"jff": leer_jff_pila, "json": leer_json_pila}[formato](contenido, nombre=nombre)


def guardar_archivo_pila(automata, ruta):
    Path(ruta).write_text(escribir_pila(automata, _formato_de(ruta)), encoding="utf-8")


def leer_archivo_pila(ruta):
    ruta = Path(ruta)
    formato = _formato_de(ruta)
    if ruta.stat().st_size > LIMITE_BYTES:
        raise FormatoInvalido(f"El archivo pesa más de {LIMITE_BYTES // 1_000_000} MB y no se lee.")
    return leer_pila(ruta.read_bytes(), formato, nombre=ruta.stem)
