"""Pruebas de la pestaña «Autómatas de pila» (src/app_pila.py y src/controlador_pila.py), Práctica 6, Ejercicio 2.

Se usa una página simulada y se llama a los mismos manejadores que ejecutan los botones, con la interfaz real de
Flet debajo: así se comprueba que la pantalla se arma, que se puede definir un autómata de pila (estados,
transiciones, símbolo inicial de la pila y criterio de aceptación), que la simulación avanza y retrocede por
transición mostrando el estado, la entrada pendiente, el tope y la pila, y que los errores se muestran.
"""

from types import SimpleNamespace

import flet as ft
import pytest

import app as ui
import app_pila as AP
import controlador as K
import controlador_pila as C
import formatos as F
import lista5_pila as L5
import pila as P
from pila import AutomataPila, AutomataPilaInvalido


class PaginaFalsa:
    def __init__(self):
        self.controls = []
        self.actualizaciones = 0
        self.title = self.theme_mode = self.padding = None

    def add(self, *controles):
        self.controls += controles

    def update(self):
        self.actualizaciones += 1


@pytest.fixture
def vista(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "CARPETA_SALIDAS", tmp_path / "salidas")
    monkeypatch.setattr(K, "RAIZ", tmp_path)
    v = AP.VistaPila(PaginaFalsa())
    v.tmp = tmp_path
    return v


def spans(control):
    return "".join(s.text for s in control.spans)


def textos(columna):
    return [c.value for c in columna.controls if isinstance(c, ft.Text)]


# ---------------------------------------------------------------------------
# Lógica de la pestaña (controlador_pila.py)
# ---------------------------------------------------------------------------

def test_el_autómata_nuevo_y_el_de_ejemplo_son_validos():
    n = C.pila_nueva()
    assert n.alfabeto == ["a", "b"] and n.alfabeto_pila == ["Z", "X"] and n.inicial == "q0" and n.fondo == "Z"
    assert n.validar() == ["El criterio es por estado final y no hay ningún estado final."]
    e = C.pila_de_ejemplo()
    assert e.validar() == [] and e.fondo == "X" and e.acepta("aabb")
    assert C.nombre_de_estado_libre(n) == "q1"
    n.agregar_estado("q1")
    assert C.nombre_de_estado_libre(n) == "q2"


def test_aplicar_alfabetos():
    p = L5.EJERCICIOS["ej345"].automata()
    perdidas, de_sigma, de_gamma = C.aplicar_alfabetos(p, "0, 1", "Z, X", "Z")
    assert (perdidas, de_sigma, de_gamma) == (0, [], [])
    perdidas, de_sigma, de_gamma = C.aplicar_alfabetos(p, "0", "Z", "Z")
    assert de_sigma == ["1"] and de_gamma == ["X"] and perdidas == 4
    assert p.alfabeto == ["0"] and p.alfabeto_pila == ["Z"]
    assert all("X" not in t.retira + t.apila and t.lee != "1" for t in p.transiciones())


def test_aplicar_alfabetos_cambia_el_simbolo_inicial_y_lo_deja_en_gamma():
    p = C.pila_nueva()
    C.aplicar_alfabetos(p, "ab", "X", "W")
    assert p.fondo == "W" and "W" in p.alfabeto_pila and "Z" not in p.alfabeto_pila
    C.aplicar_alfabetos(p, "b a", "", "Z")
    assert p.alfabeto == ["b", "a"] and p.alfabeto_pila == ["Z"] and p.fondo == "Z"


@pytest.mark.parametrize("sigma,gamma,fondo,mensaje", [
    ("", "Z", "Z", "al menos un símbolo"),
    ("a", "Z", "", "un solo símbolo"), ("a", "Z", "ZX", "un solo símbolo"), ("a", "Z", "λ", "un solo símbolo"),
    ("aλ", "Z", "Z", "λ"),
])
def test_aplicar_alfabetos_incorrecto(sigma, gamma, fondo, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        C.aplicar_alfabetos(C.pila_nueva(), sigma, gamma, fondo)


def test_aplicar_alfabetos_incorrecto_no_cambia_nada():
    p = L5.EJERCICIOS["ej345"].automata()
    copia = p.copiar()
    with pytest.raises(ValueError):
        C.aplicar_alfabetos(p, "01", "ZX", "")
    assert p == copia


def test_agregar_transicion_y_textos():
    p = C.pila_nueva()
    t = C.agregar_transicion(p, "q0", "a", "Z", "q0", "XZ")
    assert C.texto_de_transicion(t) == "q0 —a, Z / XZ→ q0"
    assert C.texto_de_transicion(C.agregar_transicion(p, "q0", "", "", "q0", "")) == "q0 —λ, λ / λ→ q0"
    with pytest.raises(AutomataPilaInvalido, match="origen"):
        C.agregar_transicion(p, None, "a", "Z", "q0", "Z")
    with pytest.raises(AutomataPilaInvalido, match="alfabeto de pila"):
        C.agregar_transicion(p, "q0", "a", "Q", "q0", "Z")


def test_resumen():
    assert "no determinista" in C.resumen(L5.EJERCICIOS["ej346"].automata())
    texto = C.resumen(L5.EJERCICIOS["ej348"].automata())
    assert "determinista" in texto and "no determinista" not in texto and "por estado final" in texto and "(1 final)" in texto


def test_ejemplos_y_archivos_disponibles():
    ejemplos = C.ejemplos_disponibles()
    assert ejemplos[0][0] == "anexo1" and [c for c, _ in ejemplos[1:]] == list(L5.EJERCICIOS)
    for clave, _ in ejemplos:
        assert C.cargar_ejemplo(clave).validar() == []
    with pytest.raises(F.FormatoInvalido, match="No hay un ejemplo"):
        C.cargar_ejemplo("ej999")


def test_archivos_de_pilas_listados_sin_duplicar_los_json(monkeypatch, tmp_path):
    real = K.RAIZ                                    # la del repositorio
    etiquetas = [e for e, _ in C.archivos_disponibles()]
    assert "pilas/Ej_345_0n1n.jff" in etiquetas and "pilas/Anexo_1_an_bn.json" in etiquetas
    assert "pilas/Ej_345_0n1n.json" not in etiquetas
    assert len([e for e in etiquetas if e.endswith(".jff")]) == len(L5.EJERCICIOS) + 2        # + los dos R
    assert C.cargar("pilas/Ej_345_0n1n.jff") == L5.EJERCICIOS["ej345"].automata()
    assert C.cargar(str(real / "pilas" / "Ej_357_an_bm_an_pila_vacia.json")) == L5.EJERCICIOS["ej357"].automata()


def test_guardar_en_salidas_y_volver_a_cargar(monkeypatch, tmp_path):
    monkeypatch.setattr(K, "RAIZ", tmp_path)
    monkeypatch.setattr(K, "CARPETA_SALIDAS", tmp_path / "salidas")
    a = L5.EJERCICIOS["ej350"].automata()
    rutas = C.guardar_en_salidas(a, "mi pila!", ("jff", "json"))
    assert rutas == ["salidas/mi_pila.jff", "salidas/mi_pila.json"]
    assert C.cargar(rutas[0]) == a and C.cargar(rutas[1]) == a
    assert [e for e, _ in C.archivos_disponibles()] == rutas
    (tmp_path / "salidas" / "otro.json").write_text('{"alfabeto": []}', encoding="utf-8")          # no es de pila: no se lista
    assert [e for e, _ in C.archivos_disponibles()] == rutas
    with pytest.raises(F.FormatoInvalido):
        C.guardar_en_salidas(a, "   ")


def test_textos_de_la_simulacion_del_anexo_1():
    from lienzo import SimulacionPila
    sim = SimulacionPila(C.pila_de_ejemplo(), "aabb")
    assert C.titulo_de_paso(sim) == "Inicio" and "símbolo inicial X" in C.descripcion_de_paso(sim)
    sim.ir_a(1)
    assert C.titulo_de_paso(sim) == "Paso 1: lee «a»"
    d = C.descripcion_de_paso(sim)
    assert "push(Y)" in d and "el tope era X" in d and "pila XY" in d and "tope Y" in d
    sim.ir_a(5)
    assert C.titulo_de_paso(sim) == "Paso 5: transición λ (no lee nada)" and "no se lee nada" in C.descripcion_de_paso(sim)
    assert C.lineas_de_traza(sim)[0] == "0.  (q0, aabb, X)   configuración inicial"
    assert C.lineas_de_traza(sim)[-1] == "5.  (q2, λ, X)   nop (transición λ)"
    assert C.veredicto(sim)[0] == "ACEPTADA" and "estado q2 es final" in C.veredicto(sim)[1]
    assert C.etiqueta_de_camino(sim) == "Camino 1 de 1 · acepta"
    assert C.pila_en_texto(sim) == "X"


def test_veredicto_de_rechazo_y_de_otro_camino():
    from lienzo import SimulacionPila
    sim = SimulacionPila(L5.EJERCICIOS["ej345"].automata(), "00111")
    sim.al_final()
    corto, motivo = C.veredicto(sim)
    assert corto == "RECHAZADA" and "se bloquea" in motivo and "Ninguno de los 2 caminos acepta" in motivo
    sim = SimulacionPila(L5.EJERCICIOS["ej346"].automata(), "aabbcc")
    sim.usar_camino(len(sim.caminos) - 1)
    sim.al_final()
    corto, motivo = C.veredicto(sim)
    assert corto == "ACEPTADA" and "otro camino sí" in motivo


def test_lineas_de_configuraciones_marca_la_del_camino():
    from lienzo import SimulacionPila
    sim = SimulacionPila(L5.EJERCICIOS["ej346"].automata(), "aabbcc")
    sim.ir_a(1)
    filas, total = C.lineas_de_configuraciones(sim)
    assert total == 2 and sum(1 for _, es in filas if es) == 1 and all(t.startswith("(") for t, _ in filas)


# ---------------------------------------------------------------------------
# Pantalla
# ---------------------------------------------------------------------------

def test_la_pestana_se_arma_con_el_ejemplo_del_anexo_1(vista):
    assert vista.p.nombre == "Anexo_1_an_bn" and vista.sim is None
    assert vista.campo_sigma.value == "a, b" and vista.campo_gamma.value == "X, Y" and vista.campo_fondo.value == "X"
    assert vista.lista_criterio.value == P.ESTADO_FINAL
    assert len(vista.lista_estados.controls) == 3 and len(vista.lista_transiciones.controls) == 5
    assert vista.resumen.value.startswith("Anexo_1_an_bn") and not vista.problemas.visible
    assert vista.etiqueta_paso.value == "Sin simulación" and vista.boton_siguiente.disabled
    assert len(vista.vista.content.controls[0].tabs) == 2
    assert [t.label for t in vista.vista.content.controls[0].tabs] == ["Definición y dibujo", "Simulación"]


def test_la_pestana_esta_en_la_aplicacion_principal(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "CARPETA_SALIDAS", tmp_path / "salidas")
    monkeypatch.setattr(K, "RAIZ", tmp_path)
    monkeypatch.setattr(K, "CARPETA_AUTOMATAS", tmp_path / "automatas")
    app = ui.Aplicacion(PaginaFalsa())
    etiquetas = [t.label for t in app.page.controls[-1].content.controls[0].tabs]
    assert etiquetas[-1] == "Autómatas de pila" and app.pila.vista is app.page.controls[-1].content.controls[1].controls[-1]


def test_validar_una_cadena_aceptada(vista):
    vista.campo_cadena.value = "aabb"
    vista.validar()
    assert vista.sim is not None and vista.sim.terminada and vista.sim.aceptada
    assert vista.banner.visible and vista.texto_banner.value.startswith("ACEPTADA")
    assert vista.banner.bgcolor == ft.Colors.GREEN_100
    assert "Estado: q2" in spans(vista.texto_estado) and "Entrada pendiente: λ" in spans(vista.texto_estado)
    assert vista.texto_pila.value == "Pila completa: X"
    assert vista.etiqueta_paso.value.endswith("(de 5)") and vista.boton_siguiente.disabled and not vista.boton_anterior.disabled


def test_validar_una_cadena_rechazada(vista):
    vista.campo_cadena.value = "aab"
    vista.validar()
    assert not vista.sim.aceptada
    assert vista.texto_banner.value.startswith("RECHAZADA") and vista.banner.bgcolor == ft.Colors.RED_100
    assert vista.texto_banner.color == ft.Colors.RED_900


def test_paso_a_paso_avanza_y_retrocede_mostrando_estado_entrada_tope_y_pila(vista):
    vista.campo_cadena.value = "aabb"
    vista.empezar_paso_a_paso()
    assert vista.sim.k == 0 and not vista.banner.visible and vista.boton_anterior.disabled
    assert "Entrada pendiente: aabb" in spans(vista.texto_estado) and "Tope: X" in spans(vista.texto_estado)
    esperado = [("q0", "abb", "Y", "XY"), ("q0", "bb", "Y", "XYY"), ("q1", "b", "Y", "XY"), ("q1", "λ", "X", "X"), ("q2", "λ", "X", "X")]
    for k, (estado, pendiente, tope, pila) in enumerate(esperado, start=1):
        vista.ir_a(vista.sim.k + 1)
        assert vista.sim.k == k
        s = spans(vista.texto_estado)
        assert f"Estado: {estado}" in s and f"Entrada pendiente: {pendiente}" in s and f"Tope: {tope}" in s
        assert vista.texto_pila.value == f"Pila completa: {pila}"
        assert vista.etiqueta_paso.value.startswith(f"Paso {k}")
    vista.ir_a(vista.sim.k - 1)
    assert vista.sim.k == 4 and vista.texto_pila.value == "Pila completa: X" and not vista.banner.visible
    vista.ir_a(0)
    assert vista.sim.k == 0 and vista.boton_anterior.disabled and not vista.boton_siguiente.disabled
    vista.ir_a(99)                                          # fuera de rango: se queda en el final
    assert vista.sim.k == vista.sim.ultimo


def test_la_pila_se_dibuja_como_cajas_con_el_tope_arriba(vista):
    caja = AP.pila_visual("XYY")
    simbolos = [fila.controls[0].content.value for fila in caja.controls]
    assert simbolos == ["Y", "Y", "X"]                      # el tope primero
    assert [fila.controls[1].value for fila in caja.controls] == ["← tope", "", "← fondo"]
    assert AP.pila_visual("Z").controls[0].controls[1].value == "← tope"
    assert "pila vacía" in AP.pila_visual("").content.value


def test_el_dibujo_de_la_simulacion_resalta_el_estado_y_la_transicion(vista):
    vista.campo_cadena.value = "aabb"
    vista.empezar_paso_a_paso()
    vista.ir_a(3)
    lienzo = vista.dibujo_sim.content                       # el Container del LienzoAutomata
    assert isinstance(lienzo, ft.Container)
    vista.ir_a(4)
    assert vista.sim.estado() == "q1" and vista.sim.transiciones_usadas() == (("q1", "b, Y / λ", "q1"),)


def test_varias_configuraciones_en_un_paso_y_cambio_de_camino(vista):
    vista._poner_cargado(L5.EJERCICIOS["ej346"].automata(), "prueba")
    vista.campo_cadena.value = "aabbcc"
    vista.empezar_paso_a_paso()
    vista.ir_a(1)
    assert vista.titulo_configuraciones.value == "Configuraciones de este paso (2)"
    assert len(vista.configuraciones.controls) == 2
    assert sum(1 for c in vista.configuraciones.controls if c.value.startswith("►")) == 1
    assert vista.etiqueta_camino.value.startswith("Camino 1 de") and vista.boton_camino_anterior.disabled
    vista.otro_camino(1)
    assert vista.sim.indice_de_camino == 1 and vista.sim.k == 0 and not vista.boton_camino_anterior.disabled
    for _ in range(len(vista.sim.caminos)):
        vista.otro_camino(1)
    assert vista.boton_camino_siguiente.disabled
    vista.ir_a(vista.sim.ultimo)
    assert vista.banner.visible and vista.texto_banner.value.startswith("ACEPTADA: Este camino no acepta")


def test_cadena_vacia_y_lambda(vista):
    vista._poner_cargado(L5.EJERCICIOS["ej345"].automata(), "prueba")
    for texto in ("", "λ", " λ "):
        vista.campo_cadena.value = texto
        vista.validar()
        assert vista.sim.cadena == "" and vista.sim.aceptada


def test_cadena_con_un_simbolo_fuera_del_alfabeto_muestra_el_error(vista):
    vista.campo_cadena.value = "abc"
    vista.validar()
    assert vista.mensaje_sim.visible and vista.mensaje_sim.color == ui.ROJO and "no está en el alfabeto" in vista.mensaje_sim.value
    assert vista.sim is None


def test_sin_estado_inicial_no_se_puede_simular(vista):
    vista.p.inicial = None
    vista.campo_cadena.value = "ab"
    vista.validar()
    assert "Falta el estado inicial" in vista.mensaje_sim.value and vista.sim is None


def test_los_botones_sin_simulacion_no_hacen_nada(vista):
    vista.ir_a(3)
    vista.otro_camino(1)
    assert vista.sim is None


def test_un_cambio_del_autómata_descarta_la_simulacion(vista):
    vista.campo_cadena.value = "aabb"
    vista.validar()
    assert vista.sim is not None
    vista.marcar_final("q1", True)
    assert vista.sim is None and vista.etiqueta_paso.value == "Sin simulación"


# ---- definición desde cero, solo con las acciones de la pantalla

def test_se_define_un_automata_de_pila_desde_cero(vista):
    """{0ⁿ1ⁿ : n ≥ 1} por pila vacía, definido solo con las acciones de la pantalla."""
    vista.nueva_pila()
    vista.campo_sigma.value, vista.campo_gamma.value, vista.campo_fondo.value = "0, 1", "Z, X", "Z"
    vista.aplicar_alfabetos()
    assert vista.mensaje_def.color == ui.VERDE and vista.p.alfabeto == ["0", "1"]
    vista.lista_criterio.value = P.PILA_VACIA
    vista.cambiar_criterio()
    assert vista.p.criterio == P.PILA_VACIA
    for nombre in ("q1", "q2"):
        vista.campo_estado.value = nombre
        vista.agregar_estado()
    assert vista.p.estados == ["q0", "q1", "q2"] and len(vista.lista_estados.controls) == 3
    for desde, lee, retira, hacia, apila in [("q0", "0", "Z", "q0", "XZ"), ("q0", "0", "X", "q0", "XX"), ("q0", "1", "X", "q1", ""),
                                             ("q1", "1", "X", "q1", ""), ("q1", "λ", "Z", "q2", "")]:
        vista.origen.value, vista.destino.value = desde, hacia
        vista.campo_lee.value, vista.campo_retira.value, vista.campo_apila.value = lee, retira, apila
        vista.agregar_transicion()
        assert vista.mensaje_def.color == ui.VERDE, vista.mensaje_def.value
    assert len(vista.lista_transiciones.controls) == 5 and vista.campo_lee.value == ""
    vista.campo_cadena.value = "0011"
    vista.validar()
    assert vista.sim.aceptada and vista.sim.pila() == "" and "la pila quedó vacía" in vista.texto_banner.value
    vista.campo_cadena.value = "001"
    vista.validar()
    assert not vista.sim.aceptada


def test_agregar_transicion_incorrecta_muestra_el_motivo(vista):
    vista.origen.value, vista.destino.value = "q0", "q1"
    vista.campo_lee.value, vista.campo_retira.value, vista.campo_apila.value = "c", "X", ""
    vista.agregar_transicion()
    assert vista.mensaje_def.color == ui.ROJO and "alfabeto de entrada" in vista.mensaje_def.value
    vista.campo_lee.value, vista.campo_retira.value, vista.campo_apila.value = "a", "Q", ""
    vista.agregar_transicion()
    assert "alfabeto de pila" in vista.mensaje_def.value
    vista.origen.value = None
    vista.agregar_transicion()
    assert "origen" in vista.mensaje_def.value


def test_quitar_transicion_y_estado(vista):
    n = len(vista.p.transiciones())
    vista.quitar_transicion(vista.p.transiciones()[0])
    assert len(vista.p.transiciones()) == n - 1 and "quitada" in vista.mensaje_def.value
    vista.quitar_estado("q2")
    assert "q2" not in vista.p.estados and len(vista.lista_estados.controls) == 2


def test_renombrar_y_marcar_inicial(vista):
    campo = SimpleNamespace(value="inicio")
    vista.renombrar("q0", campo)
    assert vista.p.inicial == "inicio" and vista.mensaje_def.color == ui.VERDE
    campo = SimpleNamespace(value="q1")                      # ya existe
    vista.renombrar("inicio", campo)
    assert vista.mensaje_def.color == ui.ROJO and campo.value == "inicio"
    vista.marcar_inicial("q1")
    assert vista.p.inicial == "q1"


def test_aplicar_alfabetos_incorrecto_muestra_el_motivo(vista):
    vista.campo_fondo.value = ""
    vista.aplicar_alfabetos()
    assert vista.mensaje_def.color == ui.ROJO and "un solo símbolo" in vista.mensaje_def.value
    vista.campo_fondo.value, vista.campo_sigma.value = "X", ""
    vista.aplicar_alfabetos()
    assert "al menos un símbolo" in vista.mensaje_def.value


def test_el_aviso_de_lo_que_falta_se_muestra(vista):
    vista.nueva_pila()
    assert vista.problemas.visible and "estado final" in vista.problemas.value
    vista.marcar_final("q0", True)
    assert not vista.problemas.visible


# ---- ejemplos y archivos

def test_cargar_un_ejemplo_de_la_lista(vista):
    vista.cargar_ejemplo()
    assert vista.mensaje_arch.color == ui.ROJO and "Elige un ejemplo" in vista.mensaje_arch.value
    vista.lista_ejemplos.value = "ej357"
    vista.cargar_ejemplo()
    assert vista.p == L5.EJERCICIOS["ej357"].automata() and vista.mensaje_arch.color == ui.VERDE
    assert vista.lista_criterio.value == P.PILA_VACIA and vista.campo_fondo.value == "Z"
    assert len(vista.lista_estados.controls) == 4


def test_guardar_y_cargar_archivos(vista):
    vista._poner_cargado(L5.EJERCICIOS["ej351"].automata(), "prueba")
    vista.campo_nombre.value = "mi pila"
    vista.guardar(("jff", "json"))
    assert "salidas/mi_pila.jff" in vista.mensaje_arch.value and vista.mensaje_arch.color == ui.VERDE
    assert {o.key for o in vista.lista_archivos.options} == {"salidas/mi_pila.jff", "salidas/mi_pila.json"}
    vista.nueva_pila()
    vista.lista_archivos.value = "salidas/mi_pila.jff"
    vista.cargar_elegido()
    assert vista.p == L5.EJERCICIOS["ej351"].automata()
    vista.nueva_pila()
    vista.campo_ruta.value = "salidas/mi_pila.json"
    vista.cargar_ruta()
    assert vista.p == L5.EJERCICIOS["ej351"].automata() and "Cargado salidas/mi_pila.json" in vista.mensaje_arch.value


def test_cargar_sin_elegir_o_un_archivo_que_no_es_de_pila(vista):
    vista.cargar_elegido()
    assert "Elige un archivo" in vista.mensaje_arch.value
    ruta = vista.tmp / "afd.jff"
    ruta.write_text('<structure><type>fa</type><automaton/></structure>', encoding="utf-8")
    vista.campo_ruta.value = str(ruta)
    vista.cargar_ruta()
    assert vista.mensaje_arch.color == ui.ROJO and "autómatas con pila" in vista.mensaje_arch.value
    vista.campo_ruta.value = ""
    vista.cargar_ruta()
    assert vista.mensaje_arch.color == ui.ROJO
    vista.campo_ruta.value = "no/existe.jff"
    vista.cargar_ruta()
    assert vista.mensaje_arch.color == ui.ROJO


def test_los_archivos_de_pilas_se_cargan_con_el_simulador(vista, monkeypatch):
    monkeypatch.setattr(K, "RAIZ", K.__dict__["RAIZ"])           # sin cambio: la raíz de la fixture
    real = ui.K.Path(__file__).resolve().parents[1]
    monkeypatch.setattr(K, "RAIZ", real)
    vista.lista_archivos.value = "pilas/Ej_356_figura_2.jff"
    vista.cargar_elegido()
    assert vista.p == L5.EJERCICIOS["ej356"].automata()
    vista.campo_cadena.value = "0010001"
    vista.validar()
    assert vista.sim.aceptada and vista.texto_pila.value == "Pila completa: λ"


# ---- empaquetado (Android con Flet)

def test_el_punto_de_entrada_para_flet_build_expone_la_aplicacion():
    import main as punto_de_entrada
    assert punto_de_entrada.main is ui.main and callable(punto_de_entrada.main)


def test_pyproject_configura_flet_build_para_la_carpeta_src():
    import tomllib
    from pathlib import Path
    datos = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8"))
    assert datos["tool"]["flet"]["app"]["path"] == "src" and datos["tool"]["flet"]["org"]
    assert datos["project"]["dependencies"] == ["flet==0.86.5"]
    assert (Path(__file__).resolve().parents[1] / "src" / "main.py").is_file()
