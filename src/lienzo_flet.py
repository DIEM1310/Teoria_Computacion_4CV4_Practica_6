"""Pinta sobre un lienzo de Flet (`flet.canvas.Canvas`) la escena que calcula lienzo.py (Práctica 5, Ejercicio 3).

El dibujo se programa directamente sobre el lienzo: círculos, trazos, puntas de flecha y textos. No se usa
ninguna biblioteca que dibuje autómatas ni ninguna imagen generada afuera. Los estados se arrastran con el
ratón (o con el dedo) y las posiciones quedan guardadas en el autómata (`automata.posiciones`), de modo que
sobreviven al avanzar y retroceder en una simulación y se escriben en el .jff.
"""

import flet as ft
import flet.canvas as cv

import lienzo as Z

BORDE = ft.Colors.BLUE_GREY_200


def _pintura(color, estilo, grosor=1.0):
    return ft.Paint(color=color, style=estilo, stroke_width=grosor, anti_alias=True,
                    stroke_cap=ft.StrokeCap.ROUND, stroke_join=ft.StrokeJoin.ROUND)


def formas_de_flet(escena):
    """Convierte las formas de la escena en formas de `flet.canvas`, en el mismo orden."""
    salida = []
    for f in escena.formas:
        if isinstance(f, Z.Circulo):
            if f.relleno:
                salida.append(cv.Circle(f.x, f.y, f.radio, _pintura(f.relleno, ft.PaintingStyle.FILL)))
            salida.append(cv.Circle(f.x, f.y, f.radio, _pintura(f.trazo, ft.PaintingStyle.STROKE, f.grosor)))
        elif isinstance(f, Z.Curva):
            p = f.puntos
            elementos = [cv.Path.MoveTo(*p[0])]
            if f.tipo == "recta":
                elementos.append(cv.Path.LineTo(*p[1]))
            elif f.tipo == "cuadratica":
                elementos.append(cv.Path.QuadraticTo(p[1][0], p[1][1], p[2][0], p[2][1]))
            else:
                elementos.append(cv.Path.CubicTo(p[1][0], p[1][1], p[2][0], p[2][1], p[3][0], p[3][1]))
            salida.append(cv.Path(elementos, _pintura(f.color, ft.PaintingStyle.STROKE, f.grosor)))
        elif isinstance(f, Z.Poligono):
            a, b, c = f.puntos
            salida.append(cv.Path([cv.Path.MoveTo(*a), cv.Path.LineTo(*b), cv.Path.LineTo(*c), cv.Path.Close()],
                                  _pintura(f.relleno, ft.PaintingStyle.FILL)))
        elif isinstance(f, Z.Texto):
            estilo = ft.TextStyle(size=f.tamano, color=f.color,
                                  weight=ft.FontWeight.BOLD if f.negrita else ft.FontWeight.NORMAL,
                                  bgcolor=ft.Colors.with_opacity(0.85, ft.Colors.WHITE) if f.arista else None)
            salida.append(cv.Text(f.x, f.y, f.valor, style=estilo, alignment=ft.Alignment.CENTER))
    return salida


class LienzoAutomata:
    """Recuadro con el dibujo de un autómata que se puede reubicar arrastrando los estados.

    `control` es lo que se agrega a la pantalla. `poner` cambia el autómata o lo que se resalta sin perder las
    posiciones que el usuario ya dio a los estados.
    """

    def __init__(self, automata=None, ancho=700, alto=380, activos=(), resaltadas=(), al_mover=None):
        self.marco = (float(ancho), float(alto))
        self.al_mover = al_mover
        self.automata = None
        self.posiciones = {}
        self.radios = {}
        self.activos = ()
        self.resaltadas = ()
        self.escena = None
        self.arrastrando = None
        self.desfase = (0.0, 0.0)
        self.canvas = cv.Canvas(shapes=[], width=ancho, height=alto)
        self.detector = ft.GestureDetector(
            content=self.canvas, drag_interval=12, mouse_cursor=ft.MouseCursor.MOVE,
            on_pan_start=self._al_empezar, on_pan_update=self._al_arrastrar, on_pan_end=self._al_soltar)
        self.control = ft.Container(
            width=ancho, height=alto, border=ft.Border.all(1, BORDE), border_radius=ft.BorderRadius.all(8),
            bgcolor=ft.Colors.WHITE, clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=0,
                              controls=[ft.Row(scroll=ft.ScrollMode.AUTO, spacing=0, controls=[self.detector])]))
        if automata is not None:
            self.poner(automata, activos, resaltadas)

    # ------------------------------------------------------------------ estado
    def poner(self, automata, activos=(), resaltadas=()):
        """Muestra `automata`; conserva las posiciones de los estados que ya tenían una."""
        mismo = automata is self.automata
        previas = self.posiciones if mismo else None
        self.automata = automata
        self.radios = Z.radios_de(automata)
        self.posiciones = Z.posiciones_de_lienzo(automata, previas)
        self.activos, self.resaltadas = tuple(activos), tuple(resaltadas)
        self._pintar()

    def _pintar(self, actualizar=False):
        a = self.automata
        if a is None or not a.estados:
            self.canvas.shapes = [cv.Text(self.marco[0] / 2, self.marco[1] / 2, "Aún no hay estados",
                                          style=ft.TextStyle(size=15, color=Z.ETIQUETA), alignment=ft.Alignment.CENTER)]
            self.escena = None
        else:
            self.escena = Z.escena(a, self.posiciones, self.activos, self.resaltadas)
            self.canvas.shapes = formas_de_flet(self.escena)
            self.canvas.width = max(self.marco[0] - 4, self.escena.ancho)
            self.canvas.height = max(self.marco[1] - 4, self.escena.alto)
        if actualizar:
            try:
                self.canvas.update()
            except RuntimeError:       # el lienzo aún no está en la página (pruebas sin ventana)
                pass

    # ------------------------------------------------------------------ arrastre
    def _al_empezar(self, e):
        x, y = e.local_position.x, e.local_position.y
        q = Z.estado_en(self.posiciones, self.radios, x, y)
        self.arrastrando = q
        if q is not None:
            px, py = self.posiciones[q]
            self.desfase = (px - x, py - y)

    def _al_arrastrar(self, e):
        if self.arrastrando is None:
            return
        self.arrastrar_a(self.arrastrando, e.local_position.x + self.desfase[0], e.local_position.y + self.desfase[1])

    def arrastrar_a(self, estado, x, y):
        """Lleva `estado` al punto (x, y) del lienzo (lo que hace el ratón al arrastrar) y repinta."""
        self.posiciones = Z.mover_estado(self.posiciones, self.radios, estado, x, y,
                                         ancho=self.canvas.width, alto=self.canvas.height)
        self._pintar(actualizar=True)

    def _al_soltar(self, e):
        if self.arrastrando is None:
            return
        self.arrastrando = None
        self.guardar_posiciones()
        self._pintar(actualizar=True)
        if self.al_mover:
            self.al_mover(self)

    def guardar_posiciones(self):
        """Deja las posiciones en el autómata: así se conservan entre pasos y se guardan en el .jff."""
        self.automata.posiciones = {q: (round(x, 1), round(y, 1)) for q, (x, y) in self.posiciones.items()}


def nuevo_lienzo(automata, ancho=700, alto=380, activos=(), resaltadas=()):
    """Atajo: un lienzo ya dibujado; devuelve (objeto, control)."""
    lienzo = LienzoAutomata(automata, ancho, alto, activos, resaltadas)
    return lienzo
