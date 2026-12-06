"""Pestaña «Autómatas de pila» del simulador (Práctica 6, Ejercicio 2).

Solo arma la pantalla y llama a las funciones de controlador_pila.py, pila.py, lienzo.py y formatos_pila.py; no
calcula nada por su cuenta. Reutiliza el lienzo de la Práctica 5 (`LienzoAutomata`) para el dibujo y la simulación
gráfica (`SimulacionPila`) para recorrer el cómputo, de modo que la lógica de la simulación sigue separada de la
interfaz.

Dos secciones:

* *Definición y dibujo*: alfabetos Σ y Γ, símbolo inicial de la pila, criterio de aceptación, estados (inicial y
  finales), transiciones `lee, retira / apila`, ejemplos, archivos .jff y .json y el dibujo sobre el lienzo.
* *Simulación*: se escribe una cadena y se avanza o retrocede por transición; se resaltan el estado y la
  transición de cada paso y se muestran la entrada pendiente, el tope y la pila completa, además de todas las
  configuraciones del paso (estado, entrada pendiente y pila) y los caminos del cómputo.
"""

import flet as ft

import controlador as K
import controlador_pila as C
import pila as P
from lenguajes import LAMBDA
from lienzo import SimulacionPila
from lienzo_flet import LienzoAutomata

GRIS = ft.Colors.BLUE_GREY_700
ROJO = ft.Colors.RED_700
VERDE = ft.Colors.GREEN_800
AZUL = ft.Colors.BLUE_800
ACTIVO = ft.Colors.DEEP_ORANGE_800


def dibujo_de_pila(automata, ancho=720, alto=380, activos=(), resaltadas=()):
    """Recuadro con el autómata de pila dibujado sobre el lienzo; los estados se arrastran con el ratón."""
    return LienzoAutomata(automata, ancho, alto, activos, resaltadas).control


def pila_visual(pila):
    """La pila como una columna de cajas: el tope arriba (resaltado) y el fondo abajo."""
    if not pila:
        return ft.Container(padding=8, border=ft.Border.all(1, ft.Colors.BLUE_GREY_200), border_radius=ft.BorderRadius.all(6),
                            content=ft.Text(f"{LAMBDA}  (pila vacía)", color=GRIS))
    cajas = []
    for i, simbolo in enumerate(reversed(pila)):
        es_tope = i == 0
        cajas.append(ft.Row(spacing=8, controls=[
            ft.Container(width=64, height=32, alignment=ft.Alignment.CENTER,
                         bgcolor=ft.Colors.AMBER_200 if es_tope else ft.Colors.BLUE_GREY_50,
                         border=ft.Border.all(2 if es_tope else 1, ACTIVO if es_tope else ft.Colors.BLUE_GREY_300),
                         content=ft.Text(simbolo, size=16, weight=ft.FontWeight.BOLD if es_tope else ft.FontWeight.NORMAL)),
            ft.Text("← tope" if es_tope else ("← fondo" if i == len(pila) - 1 else ""), size=12, color=GRIS)]))
    return ft.Column(spacing=2, controls=cajas)


class VistaPila:
    def __init__(self, page: ft.Page):
        self.page = page
        self.p = C.pila_de_ejemplo()
        self.sim = None                 # SimulacionPila que lleva el paso que se muestra (lienzo.py)
        self._armar_definicion()
        self._armar_simulacion()
        self.vista = ft.Tabs(length=2, expand=True, content=ft.Column(expand=True, controls=[
            ft.TabBar(tabs=[ft.Tab(label="Definición y dibujo"), ft.Tab(label="Simulación")]),
            ft.TabBarView(expand=True, controls=[self.vista_definicion, self.vista_simulacion])]))
        self._pintar(editor=True)

    # ------------------------------------------------------------------ utilidades
    def avisar(self, control, texto, color=GRIS):
        control.value = texto
        control.color = color
        control.visible = bool(texto)

    def intentar(self, control, accion):
        """Ejecuta la acción; si falla por una entrada incorrecta, muestra el motivo en `control`."""
        try:
            accion()
            return True
        except (ValueError, OSError) as error:
            self.avisar(control, str(error), ROJO)
            self.page.update()
            return False

    def cambio(self, editor=False):
        """El autómata cambió: la simulación en curso ya no vale."""
        self.sim = None
        self.refrescar(editor=editor)

    def refrescar(self, editor=False):
        self._pintar(editor)
        self.page.update()

    def _pintar(self, editor=False):
        p = self.p
        self.resumen.value = C.resumen(p)
        problemas = p.validar()
        self.avisar(self.problemas, "Falta completar la definición: " + " ".join(problemas) if problemas else "", ROJO)
        self.campo_sigma.value = ", ".join(p.alfabeto)
        self.campo_gamma.value = ", ".join(p.alfabeto_pila)
        self.campo_fondo.value = p.fondo
        self.lista_criterio.value = p.criterio
        self.campo_nombre.value = p.nombre or "pila"
        if editor:
            self._armar_estados()
            self._armar_selectores()
        self._armar_transiciones()
        self.dibujo_def.content = dibujo_de_pila(p)
        self._refrescar_archivos()
        self._refrescar_simulacion()

    # ================================================================== Definición y dibujo
    def _armar_definicion(self):
        self.resumen = ft.Text(weight=ft.FontWeight.BOLD, color=AZUL)
        self.problemas = ft.Text(visible=False, color=ROJO)
        self.mensaje_def = ft.Text(visible=False)
        self.campo_sigma = ft.TextField(label="Alfabeto de entrada Σ", hint_text="Ejemplo: a, b", width=200,
                                        on_submit=self.aplicar_alfabetos)
        self.campo_gamma = ft.TextField(label="Alfabeto de pila Γ", hint_text="Ejemplo: Z, X", width=200,
                                        on_submit=self.aplicar_alfabetos)
        self.campo_fondo = ft.TextField(label="Símbolo inicial de la pila", hint_text="Z", width=200,
                                        on_submit=self.aplicar_alfabetos)
        self.lista_criterio = ft.Dropdown(
            label="Criterio de aceptación", width=240, value=self.p.criterio,
            options=[ft.DropdownOption(key=k, text=v) for k, v in P.CRITERIOS.items()], on_select=self.cambiar_criterio)
        self.campo_estado = ft.TextField(label="Nuevo estado", hint_text="Ejemplo: q1", width=170, on_submit=self.agregar_estado)
        self.lista_estados = ft.Column(spacing=4)
        self.origen = ft.Dropdown(label="Desde", width=110, options=[])
        self.destino = ft.Dropdown(label="Hacia", width=110, options=[])
        self.campo_lee = ft.TextField(label="Lee", hint_text="λ", width=80)
        self.campo_retira = ft.TextField(label="Retira del tope", hint_text="λ", width=120)
        self.campo_apila = ft.TextField(label="Apila", hint_text="λ", width=100, on_submit=self.agregar_transicion)
        self.lista_transiciones = ft.Column(spacing=2)
        self.dibujo_def = ft.Container()
        # archivos y ejemplos
        self.lista_ejemplos = ft.Dropdown(label="Ejemplos (Lista 5 y Anexo 1)", width=560, enable_filter=True,
                                          options=[ft.DropdownOption(key=k, text=t) for k, t in C.ejemplos_disponibles()])
        self.lista_archivos = ft.Dropdown(label="Archivos .jff y .json", width=560, options=[], enable_filter=True)
        self.campo_ruta = ft.TextField(label="O escribe una ruta", hint_text="pilas/Ej_345_0n1n.jff", width=460,
                                       on_submit=self.cargar_ruta)
        self.campo_nombre = ft.TextField(label="Nombre del archivo", width=260, value="pila")
        self.mensaje_arch = ft.Text(visible=False)
        self.vista_definicion = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True, controls=[
            self.resumen, self.problemas,
            ft.Text("Define Σ, Γ, el símbolo inicial de la pila, el criterio de aceptación, los estados y las transiciones "
                    "«lee, retira / apila». En «retira» y «apila» la primera letra es la del tope; λ o vacío significa nada "
                    "(en «Lee», no consumir entrada; en «Retira», no mirar la pila; en «Apila», no agregar nada).", color=GRIS),
            ft.Row(wrap=True, controls=[
                self.campo_sigma, self.campo_gamma, self.campo_fondo, self.lista_criterio,
                ft.Button(content="Aplicar", icon=ft.Icons.CHECK, on_click=self.aplicar_alfabetos),
                ft.OutlinedButton(content="Autómata nuevo", icon=ft.Icons.RESTART_ALT, on_click=self.nueva_pila)]),
            self.mensaje_def,
            ft.Row(wrap=True, spacing=24, vertical_alignment=ft.CrossAxisAlignment.START, controls=[
                ft.Column(spacing=6, controls=[
                    ft.Text("Estados", weight=ft.FontWeight.BOLD),
                    ft.Text("Cambia el nombre y pulsa Enter; la bandera marca el estado inicial.", size=12, color=GRIS),
                    ft.Row(controls=[self.campo_estado, ft.Button(content="Agregar", icon=ft.Icons.ADD, on_click=self.agregar_estado)]),
                    self.lista_estados]),
                ft.Column(spacing=6, controls=[
                    ft.Text("Transiciones δ", weight=ft.FontWeight.BOLD),
                    ft.Row(wrap=True, controls=[self.origen, self.campo_lee, self.campo_retira, self.destino, self.campo_apila,
                                                ft.Button(content="Agregar transición", icon=ft.Icons.ADD, on_click=self.agregar_transicion)]),
                    self.lista_transiciones])]),
            ft.Text("Diagrama (arrastra los estados para reubicarlos)", weight=ft.FontWeight.BOLD),
            self.dibujo_def,
            ft.Divider(),
            ft.Text("Ejemplos y archivos", size=18, weight=ft.FontWeight.BOLD),
            ft.Text("Los archivos .jff se abren también en JFLAP (<type>pda</type>); el .json es el formato propio del simulador. "
                    "Se guardan en la carpeta salidas/ del proyecto.", color=GRIS),
            ft.Row(wrap=True, controls=[self.lista_ejemplos, ft.Button(content="Cargar el ejemplo", icon=ft.Icons.PLAY_LESSON,
                                                                     on_click=self.cargar_ejemplo)]),
            ft.Row(wrap=True, controls=[self.lista_archivos,
                                         ft.IconButton(icon=ft.Icons.REFRESH, tooltip="Actualizar la lista",
                                                       on_click=lambda e: self._refrescar_archivos(True)),
                                         ft.Button(content="Cargar el elegido", icon=ft.Icons.FOLDER_OPEN, on_click=self.cargar_elegido)]),
            ft.Row(wrap=True, controls=[self.campo_ruta, ft.Button(content="Cargar la ruta", icon=ft.Icons.FILE_OPEN,
                                                                    on_click=self.cargar_ruta)]),
            ft.Row(wrap=True, controls=[
                self.campo_nombre,
                ft.Button(content="Guardar .jff", icon=ft.Icons.SAVE, on_click=lambda e: self.guardar(("jff",))),
                ft.Button(content="Guardar .json", icon=ft.Icons.SAVE, on_click=lambda e: self.guardar(("json",))),
                ft.Button(content="Guardar los dos", icon=ft.Icons.SAVE_ALT, on_click=lambda e: self.guardar(("jff", "json")))]),
            self.mensaje_arch,
        ])

    def aplicar_alfabetos(self, e=None):
        def accion():
            perdidas, de_sigma, de_gamma = C.aplicar_alfabetos(self.p, self.campo_sigma.value, self.campo_gamma.value,
                                                               self.campo_fondo.value)
            texto = "Alfabetos actualizados."
            if de_sigma or de_gamma:
                texto += f" Se quitaron {', '.join(de_sigma + de_gamma)} y {perdidas} transiciones que los usaban."
            self.avisar(self.mensaje_def, texto, VERDE)
            self.cambio(editor=True)
        self.intentar(self.mensaje_def, accion)

    def cambiar_criterio(self, e=None):
        def accion():
            self.p.establecer_criterio(self.lista_criterio.value)
            self.avisar(self.mensaje_def, f"Criterio de aceptación: {P.CRITERIOS[self.p.criterio].lower()}.", VERDE)
            self.cambio(editor=True)
        self.intentar(self.mensaje_def, accion)

    def nueva_pila(self, e=None):
        self.p = C.pila_nueva()
        self.avisar(self.mensaje_def, "Autómata nuevo: Σ = {a, b}, Γ = {Z, X} y un estado inicial q0.", VERDE)
        self.cambio(editor=True)

    # ---- estados
    def agregar_estado(self, e=None):
        def accion():
            nombre = (self.campo_estado.value or "").strip() or C.nombre_de_estado_libre(self.p)
            self.p.agregar_estado(nombre, inicial=self.p.inicial is None)
            self.campo_estado.value = ""
            self.avisar(self.mensaje_def, f"Estado {nombre} agregado.", VERDE)
            self.cambio(editor=True)
        self.intentar(self.mensaje_def, accion)

    def _armar_estados(self):
        filas = []
        for q in self.p.estados:
            campo = ft.TextField(value=q, width=130, dense=True, text_size=14, tooltip="Nombre del estado")
            campo.on_submit = lambda e, q=q, campo=campo: self.renombrar(q, campo)
            filas.append(ft.Row(spacing=2, controls=[
                campo,
                ft.IconButton(icon=ft.Icons.FLAG, tooltip="Estado inicial",
                              icon_color=VERDE if q == self.p.inicial else ft.Colors.BLUE_GREY_200,
                              on_click=lambda e, q=q: self.marcar_inicial(q)),
                ft.Checkbox(label="Final", value=self.p.es_final(q), tooltip="Solo cuenta con el criterio por estado final",
                            on_change=lambda e, q=q: self.marcar_final(q, e.control.value)),
                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="Quitar estado", icon_color=ROJO,
                              on_click=lambda e, q=q: self.quitar_estado(q))]))
        self.lista_estados.controls = filas or [ft.Text("Sin estados", color=GRIS)]

    def renombrar(self, q, campo):
        def accion():
            nuevo = (campo.value or "").strip()
            self.p.renombrar_estado(q, nuevo)
            self.avisar(self.mensaje_def, f"{q} ahora se llama {nuevo}.", VERDE)
            self.cambio(editor=True)
        if not self.intentar(self.mensaje_def, accion):
            campo.value = q
            self.page.update()

    def marcar_inicial(self, q):
        self.p.establecer_inicial(q)
        self.cambio(editor=True)

    def marcar_final(self, q, valor):
        self.p.marcar_final(q, bool(valor))
        self.cambio(editor=False)

    def quitar_estado(self, q):
        self.p.quitar_estado(q)
        self.avisar(self.mensaje_def, f"Estado {q} quitado, con sus transiciones.", VERDE)
        self.cambio(editor=True)

    # ---- transiciones
    def _armar_selectores(self):
        opciones = [ft.DropdownOption(key=q, text=q) for q in self.p.estados]
        self.origen.options = opciones
        self.destino.options = [ft.DropdownOption(key=q, text=q) for q in self.p.estados]
        if self.origen.value not in self.p.estados:
            self.origen.value = self.p.inicial
        if self.destino.value not in self.p.estados:
            self.destino.value = self.p.inicial

    def _armar_transiciones(self):
        filas = []
        for t in self.p.transiciones():
            filas.append(ft.Row(spacing=2, controls=[
                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="Quitar transición", icon_color=ROJO, icon_size=18,
                              on_click=lambda e, t=t: self.quitar_transicion(t)),
                ft.Text(C.texto_de_transicion(t), selectable=True, size=14)]))
        self.lista_transiciones.controls = filas or [ft.Text("Sin transiciones", color=GRIS)]

    def agregar_transicion(self, e=None):
        def accion():
            t = C.agregar_transicion(self.p, self.origen.value, self.campo_lee.value, self.campo_retira.value,
                                     self.destino.value, self.campo_apila.value)
            for campo in (self.campo_lee, self.campo_retira, self.campo_apila):
                campo.value = ""
            self.avisar(self.mensaje_def, f"Transición agregada: {C.texto_de_transicion(t)} ({t.operacion()}).", VERDE)
            self.cambio(editor=False)
        self.intentar(self.mensaje_def, accion)

    def quitar_transicion(self, t):
        self.p.quitar_transicion(t)
        self.avisar(self.mensaje_def, f"Transición quitada: {C.texto_de_transicion(t)}.", VERDE)
        self.cambio(editor=False)

    # ---- archivos y ejemplos
    def _refrescar_archivos(self, avisar=False):
        opciones = [ft.DropdownOption(key=ruta, text=ruta) for ruta, _ in C.archivos_disponibles()]
        self.lista_archivos.options = opciones
        if self.lista_archivos.value not in {o.key for o in opciones}:
            self.lista_archivos.value = None
        if avisar:
            self.page.update()

    def _poner_cargado(self, automata, origen):
        self.p = automata
        self.avisar(self.mensaje_arch, f"Cargado {origen}: {len(automata.estados)} estados, "
                                       f"{len(automata.transiciones())} transiciones, {P.CRITERIOS[automata.criterio].lower()}.", VERDE)
        self.avisar(self.mensaje_def, "", GRIS)
        self.cambio(editor=True)

    def cargar_ejemplo(self, e=None):
        clave = self.lista_ejemplos.value
        if not clave:
            self.avisar(self.mensaje_arch, "Elige un ejemplo de la lista.", ROJO)
            self.page.update()
            return
        self.intentar(self.mensaje_arch, lambda: self._poner_cargado(C.cargar_ejemplo(clave), f"el ejemplo {clave}"))

    def cargar_elegido(self, e=None):
        ruta = self.lista_archivos.value
        if not ruta:
            self.avisar(self.mensaje_arch, "Elige un archivo de la lista.", ROJO)
            self.page.update()
            return
        self.intentar(self.mensaje_arch, lambda: self._poner_cargado(C.cargar(ruta), ruta))

    def cargar_ruta(self, e=None):
        texto = self.campo_ruta.value or ""
        self.intentar(self.mensaje_arch, lambda: self._poner_cargado(C.cargar(texto), texto.strip()))

    def guardar(self, formatos):
        def accion():
            rutas = C.guardar_en_salidas(self.p, self.campo_nombre.value, formatos)
            self.avisar(self.mensaje_arch, "Guardado en " + ", ".join(rutas), VERDE)
            self._refrescar_archivos()
            self.page.update()
        self.intentar(self.mensaje_arch, accion)

    # ================================================================== Simulación
    def _armar_simulacion(self):
        self.campo_cadena = ft.TextField(label="Cadena", hint_text="Ejemplo: aabb (vacío o λ = cadena vacía)", width=340,
                                         on_submit=self.validar)
        self.mensaje_sim = ft.Text(visible=False)
        self.etiqueta_paso = ft.Text(weight=ft.FontWeight.BOLD)
        self.texto_estado = ft.Text(size=16, selectable=True)
        self.boton_inicio = ft.IconButton(icon=ft.Icons.FIRST_PAGE, tooltip="Al inicio", on_click=lambda e: self.ir_a(0))
        self.boton_anterior = ft.IconButton(icon=ft.Icons.CHEVRON_LEFT, tooltip="Paso anterior",
                                            on_click=lambda e: self.ir_a(self.sim.k - 1))
        self.boton_siguiente = ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT, tooltip="Paso siguiente",
                                             on_click=lambda e: self.ir_a(self.sim.k + 1))
        self.boton_final = ft.IconButton(icon=ft.Icons.LAST_PAGE, tooltip="Al final", on_click=lambda e: self.ir_a(self.sim.ultimo))
        self.etiqueta_camino = ft.Text(weight=ft.FontWeight.BOLD)
        self.boton_camino_anterior = ft.IconButton(icon=ft.Icons.ARROW_UPWARD, tooltip="Camino anterior",
                                                   on_click=lambda e: self.otro_camino(-1))
        self.boton_camino_siguiente = ft.IconButton(icon=ft.Icons.ARROW_DOWNWARD, tooltip="Camino siguiente",
                                                    on_click=lambda e: self.otro_camino(1))
        self.banner = ft.Container(visible=False, padding=12, border_radius=ft.BorderRadius.all(8))
        self.texto_banner = ft.Text(weight=ft.FontWeight.BOLD)
        self.banner.content = self.texto_banner
        self.descripcion = ft.Text(selectable=True)
        self.dibujo_sim = ft.Container()
        self.contenedor_pila = ft.Container()
        self.texto_pila = ft.Text(selectable=True, size=15, weight=ft.FontWeight.BOLD)
        self.configuraciones = ft.Column(spacing=2)
        self.titulo_configuraciones = ft.Text(weight=ft.FontWeight.BOLD)
        self.traza = ft.Column(spacing=2)
        self.vista_simulacion = ft.Column(spacing=14, scroll=ft.ScrollMode.AUTO, expand=True, controls=[
            ft.Text("Escribe una cadena y recórrela transición por transición. La aceptación exige consumir toda la cadena y "
                    "cumplir el criterio en al menos un camino; con varias transiciones aplicables, cada camino es una "
                    "configuración distinta (estado, entrada pendiente y pila).", color=GRIS),
            ft.Row(wrap=True, controls=[
                self.campo_cadena,
                ft.Button(content="Validar", icon=ft.Icons.PLAY_ARROW, on_click=self.validar),
                ft.OutlinedButton(content="Paso a paso", icon=ft.Icons.SKIP_NEXT, on_click=self.empezar_paso_a_paso)]),
            self.mensaje_sim,
            ft.Row(wrap=True, controls=[self.boton_inicio, self.boton_anterior,
                                         ft.Container(width=300, alignment=ft.Alignment.CENTER, content=self.etiqueta_paso),
                                         self.boton_siguiente, self.boton_final]),
            ft.Row(wrap=True, controls=[self.boton_camino_anterior, self.boton_camino_siguiente, self.etiqueta_camino]),
            self.texto_estado, self.banner, self.descripcion,
            ft.Row(wrap=True, spacing=24, vertical_alignment=ft.CrossAxisAlignment.START, controls=[
                self.dibujo_sim,
                ft.Container(width=210, content=ft.Column(spacing=6, controls=[
                    ft.Text("Pila", weight=ft.FontWeight.BOLD), self.contenedor_pila, self.texto_pila,
                    ft.Text("(el tope va a la derecha en el texto)", size=12, color=GRIS)])),
                ft.Container(width=360, content=ft.Column(spacing=6, controls=[self.titulo_configuraciones, self.configuraciones]))]),
            ft.Divider(),
            ft.Text("Traza del camino que se muestra: (estado, entrada pendiente, pila) y operación", weight=ft.FontWeight.BOLD),
            self.traza,
        ])

    def _cadena(self):
        return K.texto_de_cadena(self.campo_cadena.value)

    def empezar_paso_a_paso(self, e=None, al_final=False):
        def accion():
            self.sim = SimulacionPila(self.p, self._cadena())
            if al_final:
                self.sim.al_final()
            self.avisar(self.mensaje_sim, "", GRIS)
            self._refrescar_simulacion()
            self.page.update()
        self.intentar(self.mensaje_sim, accion)

    def validar(self, e=None):
        self.empezar_paso_a_paso(al_final=True)

    def ir_a(self, k):
        if self.sim is not None:
            self.sim.ir_a(k)
            self._refrescar_simulacion()
            self.page.update()

    def otro_camino(self, delta):
        if self.sim is not None:
            self.sim.usar_camino(self.sim.indice_de_camino + delta)
            self._refrescar_simulacion()
            self.page.update()

    def _refrescar_simulacion(self):
        p, sim = self.p, self.sim
        hay = sim is not None
        for b in (self.boton_inicio, self.boton_anterior, self.boton_siguiente, self.boton_final,
                  self.boton_camino_anterior, self.boton_camino_siguiente):
            b.disabled = not hay
        if not hay:
            self.etiqueta_paso.value = "Sin simulación"
            self.etiqueta_camino.value = ""
            self.texto_estado.spans = []
            self.banner.visible = False
            self.descripcion.value = ""
            self.traza.controls = []
            self.configuraciones.controls = []
            self.titulo_configuraciones.value = ""
            self.texto_pila.value = ""
            self.contenedor_pila.content = pila_visual(p.fondo if p.inicial else "")
            self.dibujo_sim.content = dibujo_de_pila(p, 640, 360)
            return
        k, ultimo = sim.k, sim.ultimo
        self.boton_inicio.disabled = self.boton_anterior.disabled = k == 0
        self.boton_siguiente.disabled = self.boton_final.disabled = k == ultimo
        self.boton_camino_anterior.disabled = sim.indice_de_camino == 0
        self.boton_camino_siguiente.disabled = sim.indice_de_camino == len(sim.caminos) - 1
        self.etiqueta_paso.value = f"{C.titulo_de_paso(sim)}  (de {ultimo})"
        self.etiqueta_camino.value = C.etiqueta_de_camino(sim)
        self.descripcion.value = C.descripcion_de_paso(sim)
        if sim.terminada:
            corto, motivo = C.veredicto(sim)
            self.texto_banner.value = f"{corto}: {motivo}"
            self.banner.bgcolor = ft.Colors.GREEN_100 if sim.aceptada else ft.Colors.RED_100
            self.texto_banner.color = ft.Colors.GREEN_900 if sim.aceptada else ft.Colors.RED_900
            self.banner.visible = True
        else:
            self.banner.visible = False
        leida = sim.leida() if sim.leida() else "∅"
        por_leer = sim.por_leer()
        self.texto_estado.spans = [
            ft.TextSpan("Estado: ", style=ft.TextStyle(color=GRIS)),
            ft.TextSpan(sim.estado(), style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=ACTIVO)),
            ft.TextSpan("   Leído: ", style=ft.TextStyle(color=GRIS)),
            ft.TextSpan(leida, style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=AZUL)),
            ft.TextSpan("   Entrada pendiente: ", style=ft.TextStyle(color=GRIS)),
            ft.TextSpan(por_leer if por_leer else LAMBDA, style=ft.TextStyle(weight=ft.FontWeight.BOLD)),
            ft.TextSpan("   Tope: ", style=ft.TextStyle(color=GRIS)),
            ft.TextSpan(sim.tope() or LAMBDA, style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=ACTIVO))]
        self.contenedor_pila.content = pila_visual(sim.pila())
        self.texto_pila.value = "Pila completa: " + C.pila_en_texto(sim)
        self.dibujo_sim.content = dibujo_de_pila(p, 640, 360, sim.activos(), sim.transiciones_usadas())
        filas, total = C.lineas_de_configuraciones(sim)
        self.titulo_configuraciones.value = f"Configuraciones de este paso ({total})"
        self.configuraciones.controls = [
            ft.Text(("► " if es else "   ") + texto, selectable=True, size=13,
                    weight=ft.FontWeight.BOLD if es else ft.FontWeight.NORMAL, color=AZUL if es else None)
            for texto, es in filas] or [ft.Text("Ninguna: el cómputo ya terminó.", color=GRIS)]
        self.traza.controls = [
            ft.Text(linea, selectable=True, size=13, weight=ft.FontWeight.BOLD if i == k else ft.FontWeight.NORMAL,
                    color=AZUL if i == k else None)
            for i, linea in enumerate(C.lineas_de_traza(sim))]
