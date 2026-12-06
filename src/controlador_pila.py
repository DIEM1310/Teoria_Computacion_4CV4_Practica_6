"""Lógica de la pestaña «Autómatas de pila» que no depende de Flet (Práctica 6).

`app_pila.py` solo arma la pantalla y llama a estas funciones y a las de pila.py, lienzo.py y formatos_pila.py; lo
que se puede probar sin abrir una ventana vive aquí: edición de los alfabetos y de las transiciones, archivos y los
textos de la simulación (paso, descripción, traza, configuraciones, veredicto).
"""

import re

import controlador as K
import formatos as F
import formatos_pila as FP
import lista5_pila as L5
import pila as P
from lenguajes import LAMBDA, parsear_alfabeto
from pila import AutomataPila, AutomataPilaInvalido

CARPETA_PILAS = "pilas"                   # relativa a la raíz del proyecto
CONFIGURACIONES_VISIBLES = 200            # configuraciones de un paso que se muestran en pantalla


# ---------------------------------------------------------------------------
# Edición
# ---------------------------------------------------------------------------

def pila_nueva():
    """Punto de partida: Σ = {a, b}, Γ = {Z, X}, símbolo inicial Z, un estado inicial q0 y criterio por estado final."""
    return AutomataPila("ab", "ZX", ["q0"], "q0", [], nombre="nuevo")


def pila_de_ejemplo():
    """El autómata del Anexo 1 del enunciado: L = {aⁿbⁿ : n ≥ 1}, con X en el fondo de la pila."""
    return L5.ANEXO1.automata()


def nombre_de_estado_libre(p):
    n = len(p.estados)
    while f"q{n}" in p.estados:
        n += 1
    return f"q{n}"


def _un_simbolo(texto, que):
    texto = (texto or "").strip()
    if len(texto) != 1 or texto == LAMBDA:
        raise AutomataPilaInvalido(f"{que} debe ser un solo símbolo (distinto de {LAMBDA}).")
    return texto


def aplicar_alfabetos(p, texto_sigma, texto_gamma, texto_fondo):
    """Cambia Σ, Γ y el símbolo inicial de la pila a lo que describen los textos ("a, b" o "ab").

    Los símbolos que ya no están se quitan junto con las transiciones que los usan; el símbolo inicial siempre
    queda en Γ. Devuelve (transiciones perdidas, símbolos quitados de Σ, símbolos quitados de Γ)."""
    sigma = parsear_alfabeto(texto_sigma or "")
    gamma = parsear_alfabeto(texto_gamma) if (texto_gamma or "").strip(", ") else []      # el símbolo inicial basta
    fondo = _un_simbolo(texto_fondo, "El símbolo inicial de la pila")
    antes = len(p.transiciones())
    if fondo not in gamma:
        gamma.append(fondo)
    p.establecer_fondo(fondo)
    quitados_sigma = [s for s in p.alfabeto if s not in sigma]
    quitados_gamma = [s for s in p.alfabeto_pila if s not in gamma]
    for s in quitados_sigma:
        p.quitar_simbolo(s)
    for s in quitados_gamma:
        p.quitar_simbolo_de_pila(s)
    for s in sigma:
        if s not in p.alfabeto:
            p.agregar_simbolo(s)
    for s in gamma:
        if s not in p.alfabeto_pila:
            p.agregar_simbolo_de_pila(s)
    p.alfabeto = list(sigma)                      # en el orden en que se escribieron
    p.alfabeto_pila = list(gamma)
    return antes - len(p.transiciones()), quitados_sigma, quitados_gamma


def agregar_transicion(p, desde, lee, retira, hacia, apila):
    """Agrega δ(desde, lee, retira) = (hacia, apila) con los textos de los campos (λ o vacío es la cadena vacía)."""
    if not desde or not hacia:
        raise AutomataPilaInvalido("Elige el estado de origen y el de destino.")
    return p.agregar_transicion(desde, (lee or "").strip(), (retira or "").strip(), hacia, (apila or "").strip())


def texto_de_transicion(t):
    """«q0 —a, Z / XZ→ q1»: la transición en una línea."""
    return f"{t.desde} —{t.etiqueta()}→ {t.hacia}"


def resumen(p):
    """Línea de resumen del autómata para la parte de arriba de la pantalla."""
    finales = len(p.finales)
    return (f"{p.nombre or 'sin nombre'} · Σ = {{{', '.join(p.alfabeto)}}} · Γ = {{{', '.join(p.alfabeto_pila)}}} · "
            f"símbolo inicial {p.fondo} · {P.CRITERIOS[p.criterio].lower()} · {len(p.estados)} estados "
            f"({finales} final{'es' if finales != 1 else ''}) · {len(p.transiciones())} transiciones · "
            + ("determinista" if p.es_determinista() else "no determinista"))


# ---------------------------------------------------------------------------
# Archivos y ejemplos
# ---------------------------------------------------------------------------

def ejemplos_disponibles():
    """[(clave, título)] de los ejercicios de la Lista 5 y del Anexo 1, para cargarlos con un clic."""
    filas = [("anexo1", "Anexo 1 · {aⁿbⁿ : n ≥ 1}, el ejemplo del enunciado")]
    for clave, e in L5.EJERCICIOS.items():
        filas.append((clave, f"Ej. {e.numero}{clave[5:]} · {e.lenguaje} · {P.CRITERIOS[e.criterio].lower()}"))
    return filas


def cargar_ejemplo(clave):
    if clave == "anexo1":
        return L5.ANEXO1.automata()
    if clave not in L5.EJERCICIOS:
        raise F.FormatoInvalido(f"No hay un ejemplo llamado «{clave}».")
    return L5.EJERCICIOS[clave].automata()


def _es_de_pila(ruta):
    try:
        texto = ruta.read_text(encoding="utf-8", errors="ignore")[:4000]
    except OSError:
        return False
    return "<type>pda</type>" in texto or re.search(r'"tipo"\s*:\s*"pda"', texto) is not None


def archivos_disponibles():
    """[(etiqueta, ruta)] de los archivos de autómatas de pila: los de pilas/ (los .jff y el .json del Anexo 1) y
    los que se guardaron en salidas/."""
    encontrados = []
    carpeta = K.RAIZ / CARPETA_PILAS
    if carpeta.is_dir():
        for p in carpeta.iterdir():
            if p.suffix.lower() == ".jff" or (p.suffix.lower() == ".json" and not p.with_suffix(".jff").exists()):
                encontrados.append(p)
    if K.CARPETA_SALIDAS.is_dir():
        encontrados += [p for p in K.CARPETA_SALIDAS.iterdir()
                        if p.suffix.lower().lstrip(".") in FP.FORMATOS_PILA and _es_de_pila(p)]
    return [(p.relative_to(K.RAIZ).as_posix(), p) for p in sorted(encontrados, key=lambda p: p.as_posix().lower())]


def cargar(texto_de_ruta):
    return FP.leer_archivo_pila(K.resolver_ruta(texto_de_ruta))


def guardar_en_salidas(p, nombre, formatos=FP.FORMATOS_PILA):
    """Guarda el autómata de pila en salidas/ en los formatos pedidos; devuelve las rutas relativas."""
    base = K.nombre_de_archivo_valido(nombre)
    K.CARPETA_SALIDAS.mkdir(exist_ok=True)
    rutas = []
    for formato in formatos:
        ruta = K.CARPETA_SALIDAS / f"{base}.{formato}"
        FP.guardar_archivo_pila(p, ruta)
        rutas.append(ruta.relative_to(K.RAIZ).as_posix())
    return rutas


# ---------------------------------------------------------------------------
# Textos de la simulación (a partir de lienzo.SimulacionPila)
# ---------------------------------------------------------------------------

def titulo_de_paso(sim):
    t = sim.transicion_usada()
    if t is None:
        return "Inicio"
    return f"Paso {sim.k}: " + (f"lee «{t.lee}»" if t.lee else "transición λ (no lee nada)")


def descripcion_de_paso(sim):
    """Qué pasó en el paso actual, en una frase."""
    c, t = sim.configuracion(), sim.transicion_usada()
    if t is None:
        return (f"Configuración inicial: estado {c.estado}, entrada «{c.restante or LAMBDA}» y la pila con solo el "
                f"símbolo inicial {sim.automata.fondo}.")
    leido = f"se lee «{t.lee}»" if t.lee else "no se lee nada (transición λ)"
    tope_antes = sim.tope(sim.k - 1) or LAMBDA
    return (f"{t.texto()}: {leido}, el tope era {tope_antes} y la operación es {t.operacion()}. "
            f"Ahora: estado {c.estado}, por leer «{c.restante or LAMBDA}», pila {P.texto_de_pila(c.pila)} "
            f"(tope {c.pila[-1:] or LAMBDA}).")


def lineas_de_traza(sim):
    """Una línea por paso del camino que se muestra: (estado, entrada pendiente, pila) y la operación."""
    filas = P.filas_de_camino(sim.camino)
    return [f"{k}.  ({q}, {w}, {pila})   {op}" for k, (q, w, pila, op) in enumerate(filas)]


def lineas_de_configuraciones(sim):
    """[(texto, es la del camino que se muestra)] de todas las configuraciones distintas del paso actual."""
    configuraciones = sim.configuraciones_del_paso()
    filas = [(c.texto(), sim.es_del_camino(c)) for c in configuraciones[:CONFIGURACIONES_VISIBLES]]
    return filas, len(configuraciones)


def etiqueta_de_camino(sim):
    n = len(sim.caminos)
    return f"Camino {sim.indice_de_camino + 1} de {n} · {'acepta' if sim.camino_acepta else 'no acepta'}"


def veredicto(sim):
    """(ACEPTADA | RECHAZADA, explicación) para el final del camino que se muestra."""
    if sim.aceptada:
        if sim.camino_acepta:
            return "ACEPTADA", f"Este camino {sim.motivo_de_final()}."
        return "ACEPTADA", (f"Este camino no acepta ({sim.motivo_de_final()}), pero otro camino sí: la cadena se acepta "
                            "porque basta un recorrido que consuma toda la cadena y cumpla el criterio.")
    n = len(sim.caminos)
    extra = " Se alcanzó el límite de configuraciones: el resultado puede estar incompleto." if sim.computo.truncado else ""
    return "RECHAZADA", f"Este camino {sim.motivo_de_final()}. Ninguno de los {n} caminos acepta.{extra}"


def pila_en_texto(sim):
    """La pila completa con el tope a la derecha, para el apartado «Pila»."""
    return P.texto_de_pila(sim.pila())


def simbolos_de_pila_de_abajo_hacia_arriba(sim):
    """Símbolos de la pila, del fondo al tope."""
    return list(sim.pila())
