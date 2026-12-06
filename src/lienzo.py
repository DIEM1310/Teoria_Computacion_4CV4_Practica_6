"""Cálculo del dibujo de un autómata sobre un lienzo y simulación gráfica paso a paso (Prácticas 5 y 6).

Este módulo NO depende de Flet ni de Tkinter: solo calcula. `escena` devuelve la lista de formas
geométricas (círculos, curvas, puntas de flecha y textos) con sus coordenadas, y `lienzo_flet.py` las pinta
sobre un `flet.canvas.Canvas`. Así las pruebas de pytest comprueban la geometría y la simulación sin abrir
ninguna ventana (apartado 3.3 del enunciado).

Convención del diagrama (la de JFLAP): una flecha sin origen marca el estado inicial, un doble círculo
marca un estado de aceptación y la transición λ se escribe λ. El eje y crece hacia abajo, como en pantalla.

Qué resuelve cada parte:

* `disposicion_inicial`: posición inicial de los estados con un procedimiento propio (capas por distancia al
  estado inicial, con las filas de cada capa ordenadas por el promedio de la fila de sus predecesores).
* `desencimar` y `mover_estado`: mantienen las posiciones distintas y los círculos sin tocarse, también
  cuando el usuario arrastra un estado sobre otro.
* `escena`: dibuja estados, estado inicial, aceptación, transiciones con etiqueta, ciclos y transiciones en
  ambos sentidos. Un ciclo se coloca del lado donde no llegan ni salen otras flechas, y una flecha que
  atravesaría otro estado se curva hasta librarlo.
* `SimulacionGrafica`: avanza y retrocede por la cadena resaltando estados activos y transiciones usadas.
* `SimulacionPila` (Práctica 6): lo mismo para un autómata de pila (`pila.py`): recorre un camino del cómputo
  mostrando el estado, la entrada pendiente y la pila, y deja ver las demás configuraciones de cada paso.
  El dibujo es el mismo: cada flecha lleva sus etiquetas `lee, retira / apila`, una por línea.
"""

import math
from dataclasses import dataclass

from lenguajes import LAMBDA

TRAZO = "#37474f"
RELLENO = "#ffffff"
ACTIVO_RELLENO = "#ffe082"
ACTIVO_TRAZO = "#e65100"
RESALTADO = "#d84315"
TEXTO = "#212121"
ETIQUETA = "#0d47a1"

MARGEN = 60.0                 # distancia mínima entre un estado y el borde del lienzo
SEPARACION_X = 160.0          # entre capas
SEPARACION_Y = 120.0          # entre filas
MAX_FILAS = 6                 # filas por columna antes de partir una capa en varias columnas
SEPARACION_X_PILA = 230.0     # un autómata de pila lleva etiquetas más anchas y de varias líneas: más sitio entre estados
SEPARACION_Y_PILA = 150.0
HUECO = 12.0                  # espacio libre mínimo entre dos círculos
PUNTOS_DE_MUESTRA = 16        # puntos con los que se revisa que una curva no cruce un estado


# ---------------------------------------------------------------------------
# Formas
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Circulo:
    x: float
    y: float
    radio: float
    relleno: str | None
    trazo: str
    grosor: float
    estado: str | None = None      # nombre del estado si es su círculo principal (no el aro de aceptación)
    activo: bool = False


@dataclass(frozen=True)
class Curva:
    """Trazo de una transición: recta (a, b), cuadrática (a, control, b) o cúbica (a, c1, c2, b)."""
    puntos: tuple
    color: str
    grosor: float
    arista: tuple | None = None    # (desde, hacia) si es el trazo de una transición
    resaltada: bool = False

    @property
    def tipo(self):
        return {2: "recta", 3: "cuadratica", 4: "cubica"}[len(self.puntos)]


@dataclass(frozen=True)
class Poligono:
    puntos: tuple
    relleno: str


@dataclass(frozen=True)
class Texto:
    x: float
    y: float
    valor: str
    tamano: float
    color: str
    negrita: bool = False
    estado: str | None = None
    arista: tuple | None = None


@dataclass(frozen=True)
class Escena:
    formas: tuple
    ancho: float
    alto: float

    def circulos_de_estado(self):
        return {f.estado: f for f in self.formas if isinstance(f, Circulo) and f.estado is not None}

    def curvas_de_transicion(self):
        return {f.arista: f for f in self.formas if isinstance(f, Curva) and f.arista is not None}

    def estados_activos(self):
        """Estados que la escena pinta como activos (lo que se resalta en el paso actual)."""
        return frozenset(q for q, c in self.circulos_de_estado().items() if c.activo)

    def transiciones_resaltadas(self):
        """Pares (desde, hacia) cuya flecha se pinta resaltada."""
        return frozenset(a for a, c in self.curvas_de_transicion().items() if c.resaltada)


# ---------------------------------------------------------------------------
# Utilidades geométricas
# ---------------------------------------------------------------------------

def radio_de(nombre):
    """Radio del círculo de un estado: crece con la longitud del nombre."""
    return min(64.0, max(26.0, 4.4 * len(nombre) + 14.0))


def minimo_x(radio):
    """Menor x del centro de un estado: deja sitio a la flecha de entrada del estado inicial."""
    return radio + 58.0


def minimo_y(radio):
    """Menor y del centro: deja sitio al ciclo que sale hacia arriba y a su etiqueta."""
    return 2.6 * radio + 24.0


def holgura(radio):
    """Espacio que hace falta a la derecha y abajo de un estado para un ciclo y su etiqueta."""
    return 2.6 * radio + 30.0


def tamano_de_letra(nombre):
    return 14.0 if len(nombre) <= 8 else max(9.0, 14.0 - 0.6 * (len(nombre) - 8))


def _unitario(dx, dy):
    largo = math.hypot(dx, dy) or 1.0
    return dx / largo, dy / largo


def _distancia(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def _en_cuadratica(a, c, b, t):
    u = 1 - t
    return (u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1])


def _punta(x, y, tx, ty, color):
    """Triángulo de la punta de una flecha en (x, y); (tx, ty) es la dirección de avance."""
    nx, ny = -ty, tx
    largo, ancho = 11.0, 5.0
    bx, by = x - tx * largo, y - ty * largo
    return Poligono(((x, y), (bx + nx * ancho, by + ny * ancho), (bx - nx * ancho, by - ny * ancho)), color)


def radios_de(automata):
    return {q: radio_de(q) for q in automata.estados}


def es_de_pila(automata):
    """True si es un autómata de pila: sus flechas llevan etiquetas `lee, retira / apila` (una por línea)."""
    return hasattr(automata, "etiquetas_de_aristas")


def _pares(automata):
    """[(desde, hacia)] de cada transición, de un autómata finito o de pila."""
    if es_de_pila(automata):
        return [(d, h) for d, _, h in automata.etiquetas_de_aristas()]
    return [(d, h) for d, _, h in automata.transiciones()]


def _aristas(automata):
    """{(desde, hacia): [etiquetas]} con λ para la cadena vacía."""
    aristas = {}
    if es_de_pila(automata):
        triples = automata.etiquetas_de_aristas()
    else:
        triples = [(d, lee if lee else LAMBDA, h) for d, lee, h in automata.transiciones()]
    for desde, etiqueta, hacia in triples:
        if etiqueta not in aristas.setdefault((desde, hacia), []):
            aristas[(desde, hacia)].append(etiqueta)
    return aristas


# ---------------------------------------------------------------------------
# Posición inicial de los estados (procedimiento propio)
# ---------------------------------------------------------------------------

def disposicion_inicial(automata):
    """Coordenadas iniciales de los estados.

    1. Capas: la capa de un estado es su distancia (en transiciones, de cualquier tipo) al estado inicial; los
       estados que no se alcanzan van juntos en una capa final.
    2. Orden dentro de cada capa: por el promedio de la fila de sus predecesores en la capa anterior, para que
       las flechas se crucen poco; a igualdad, por el orden de declaración.
    3. Una capa de más de MAX_FILAS estados se parte en varias columnas.
    4. Cada columna se centra verticalmente respecto de la más alta.

    Cada estado ocupa su propia (columna, fila), así que dos estados nunca reciben la misma posición.
    """
    estados = list(automata.estados)
    if not estados:
        return {}
    raiz = automata.inicial if automata.inicial in estados else estados[0]
    sucesores = {q: [] for q in estados}
    predecesores = {q: [] for q in estados}
    for desde, hacia in _pares(automata):
        if desde in sucesores and hacia in sucesores:
            sucesores[desde].append(hacia)
            predecesores[hacia].append(desde)
    capa = {raiz: 0}
    cola = [raiz]
    for q in cola:
        for r in sucesores[q]:
            if r not in capa:
                capa[r] = capa[q] + 1
                cola.append(r)
    sin_alcanzar = [q for q in estados if q not in capa]
    ultima = max(capa.values()) + 1
    for q in sin_alcanzar:
        capa[q] = ultima
    capas = {}
    for q in estados:
        capas.setdefault(capa[q], []).append(q)
    fila_de = {}
    orden_de_declaracion = {q: i for i, q in enumerate(estados)}
    columnas = []                                     # lista de columnas; cada una es una lista de estados
    for n in sorted(capas):
        miembros = capas[n]
        if n > 0:
            def promedio(q):
                filas = [fila_de[p] for p in predecesores[q] if p in fila_de and capa[p] < n]
                return sum(filas) / len(filas) if filas else float("inf")
            miembros = sorted(miembros, key=lambda q: (promedio(q), orden_de_declaracion[q]))
        for i in range(0, len(miembros), MAX_FILAS):
            trozo = miembros[i:i + MAX_FILAS]
            for j, q in enumerate(trozo):
                fila_de[q] = j
            columnas.append(trozo)
    alto = max(len(c) for c in columnas)
    sep_x, sep_y = (SEPARACION_X_PILA, SEPARACION_Y_PILA) if es_de_pila(automata) else (SEPARACION_X, SEPARACION_Y)
    posiciones = {}
    for k, columna in enumerate(columnas):
        for j, q in enumerate(columna):
            posiciones[q] = (MARGEN + sep_x * k + 30.0,
                             MARGEN + 40.0 + sep_y * (j + (alto - len(columna)) / 2))
    return posiciones


def desencimar(posiciones, radios, fijos=()):
    """Separa los círculos que se tocan o coinciden. De cada par que se toca se empuja el que no está en `fijos`
    (si ninguno o los dos están, el segundo), a lo largo de la recta que une los centros; si los centros
    coinciden, hacia la derecha. Devuelve posiciones nuevas, todas distintas."""
    fijos = set(fijos)
    pos = {q: (float(x), float(y)) for q, (x, y) in posiciones.items()}
    nombres = list(pos)
    for _ in range(80):
        cambio = False
        for i, a in enumerate(nombres):
            for b in nombres[i + 1:]:
                minimo = radios[a] + radios[b] + HUECO
                d = _distancia(pos[a], pos[b])
                if d >= minimo:
                    continue
                mover = a if (b in fijos and a not in fijos) else b
                quieto = b if mover == a else a
                if d < 1e-6:
                    ux, uy = 1.0, 0.0
                else:
                    ux, uy = (pos[mover][0] - pos[quieto][0]) / d, (pos[mover][1] - pos[quieto][1]) / d
                pos[mover] = (pos[quieto][0] + ux * (minimo + 0.5), pos[quieto][1] + uy * (minimo + 0.5))
                cambio = True
        if not cambio:
            break
    return pos


def mover_estado(posiciones, radios, estado, x, y, ancho=None, alto=None):
    """Posiciones tras arrastrar `estado` al punto (x, y): se mantiene dentro del lienzo y, si cae sobre otro
    estado, el otro se aparta. El estado arrastrado queda exactamente donde se soltó (si cabe)."""
    r = radios[estado]
    x = max(minimo_x(r), x) if ancho is None else min(max(minimo_x(r), x), ancho - holgura(r))
    y = max(minimo_y(r), y) if alto is None else min(max(minimo_y(r), y), alto - holgura(r))
    nuevas = dict(posiciones)
    nuevas[estado] = (x, y)
    # Se empujan los demás, no el que se arrastra.
    pos = {q: (float(px), float(py)) for q, (px, py) in nuevas.items()}
    for _ in range(80):
        cambio = False
        for otro in pos:
            if otro == estado:
                continue
            minimo = r + radios[otro] + HUECO
            d = _distancia(pos[estado], pos[otro])
            if d < minimo:
                if d < 1e-6:
                    ux, uy = 1.0, 0.0
                else:
                    ux, uy = (pos[otro][0] - pos[estado][0]) / d, (pos[otro][1] - pos[estado][1]) / d
                pos[otro] = (pos[estado][0] + ux * (minimo + 0.5), pos[estado][1] + uy * (minimo + 0.5))
                cambio = True
        if not cambio:
            break
    return desencimar(pos, radios, fijos={estado})


def posiciones_de_lienzo(automata, previas=None):
    """Posiciones con que se dibuja el autómata.

    Se respetan las que ya tiene cada estado (las de `previas`, si se dan, o las del propio autómata, que
    vienen por ejemplo de un .jff o de haber arrastrado los estados) y a los que no tienen se les da la de
    `disposicion_inicial`. El resultado se desplaza para que nada quede en coordenadas negativas y se separan
    los estados que quedaran encimados.
    """
    if not automata.estados:
        return {}
    radios = radios_de(automata)
    fuente = automata.posiciones if previas is None else previas
    conocidas = {q: (float(fuente[q][0]), float(fuente[q][1])) for q in automata.estados if q in fuente}
    if len(conocidas) == len(automata.estados):
        pos = dict(conocidas)
    else:
        inicial = disposicion_inicial(automata)
        pos = {q: conocidas.get(q, inicial[q]) for q in automata.estados}
    base = conocidas or pos                      # lo que ya estaba colocado decide cuánto se desplaza el dibujo
    dx = max(0.0, max(minimo_x(radios[q]) - base[q][0] for q in base))
    dy = max(0.0, max(minimo_y(radios[q]) - base[q][1] for q in base))
    pos = {q: (x + dx, y + dy) for q, (x, y) in pos.items()}
    nuevos = [q for q in pos if q not in conocidas]
    if conocidas:                                # a los estados nuevos se les da un lugar dentro del lienzo
        for q in nuevos:
            pos[q] = (max(pos[q][0], minimo_x(radios[q])), max(pos[q][1], minimo_y(radios[q])))
    return desencimar(pos, radios, fijos={q: 0 for q in pos if q in conocidas})


def tamano_del_lienzo(posiciones, radios, minimo=(520.0, 300.0)):
    """(ancho, alto) con que cabe el diagrama con holgura para los ciclos y las curvas."""
    if not posiciones:
        return minimo
    ancho = max(x + holgura(radios[q]) for q, (x, _) in posiciones.items())
    alto = max(y + holgura(radios[q]) for q, (_, y) in posiciones.items())
    return max(minimo[0], ancho), max(minimo[1], alto)


def estado_en(posiciones, radios, x, y):
    """Nombre del estado cuyo círculo contiene el punto (x, y), o None. Si hay varios, el último dibujado."""
    hallado = None
    for q, p in posiciones.items():
        if _distancia(p, (x, y)) <= radios[q]:
            hallado = q
    return hallado


# ---------------------------------------------------------------------------
# Transiciones
# ---------------------------------------------------------------------------

def _curva_libre(p1, r1, p2, r2, curva, obstaculos):
    """True si la flecha de p1 a p2 con esa curvatura no atraviesa ninguno de los círculos `obstaculos`."""
    (x1, y1), (x2, y2) = p1, p2
    ux, uy = _unitario(x2 - x1, y2 - y1)
    c = ((x1 + x2) / 2 - uy * curva, (y1 + y2) / 2 + ux * curva)
    for k in range(1, PUNTOS_DE_MUESTRA):
        punto = _en_cuadratica(p1, c, p2, k / PUNTOS_DE_MUESTRA)
        for centro, radio in obstaculos:
            if _distancia(punto, centro) < radio + 8.0:
                return False
    return True


def _curvaturas(aristas, pos, radios):
    """Curvatura (en píxeles, con signo) de cada flecha entre dos estados distintos.

    Una pareja de flechas en sentidos opuestos usa la misma curvatura positiva, que como se mide a la izquierda
    del sentido de la flecha las separa. Una flecha sola va recta salvo que atraviese otro estado."""
    curvaturas = {}
    for (d, h) in aristas:
        if d == h or (d, h) in curvaturas:
            continue
        obstaculos = [(pos[k], radios[k]) for k in pos if k not in (d, h)]
        if (h, d) in aristas:
            candidatas = (34.0, 50.0, 70.0, 95.0, 125.0)
            elegida = next((c for c in candidatas if _curva_libre(pos[d], radios[d], pos[h], radios[h], c, obstaculos)
                            and _curva_libre(pos[h], radios[h], pos[d], radios[d], c, obstaculos)), candidatas[0])
            curvaturas[(d, h)] = curvaturas[(h, d)] = elegida
        else:
            candidatas = (0.0, 38.0, -38.0, 76.0, -76.0, 120.0, -120.0, 170.0, -170.0)
            elegida = next((c for c in candidatas if _curva_libre(pos[d], radios[d], pos[h], radios[h], c, obstaculos)), 0.0)
            curvaturas[(d, h)] = elegida
    return curvaturas


@dataclass(frozen=True)
class _Flecha:
    """Geometría de una flecha entre dos estados antes de ponerle la etiqueta."""
    curva: Curva
    punta: Poligono
    medio: tuple            # punto de la curva donde va la etiqueta
    normal: tuple           # hacia dónde se aparta la etiqueta, de preferencia
    muestras: tuple         # puntos a lo largo del trazo, para revisar choques


def _geometria_de_flecha(p1, r1, p2, r2, curva, resaltada, arista):
    (x1, y1), (x2, y2) = p1, p2
    ux, uy = _unitario(x2 - x1, y2 - y1)
    nx, ny = -uy, ux
    cx, cy = (x1 + x2) / 2 + nx * curva, (y1 + y2) / 2 + ny * curva
    sx, sy = _unitario(cx - x1, cy - y1)
    ex, ey = _unitario(cx - x2, cy - y2)
    a = (x1 + sx * r1, y1 + sy * r1)
    b = (x2 + ex * (r2 + 2.0), y2 + ey * (r2 + 2.0))          # punta, 2 px antes del círculo
    tx, ty = _unitario(b[0] - cx, b[1] - cy)
    color = RESALTADO if resaltada else TRAZO
    grosor = 3.0 if resaltada else 1.6
    fin = (b[0] - tx * 9.0, b[1] - ty * 9.0)                   # el trazo termina en la base de la punta
    puntos = (a, (cx, cy), fin) if curva else (a, fin)
    mx, my = 0.25 * a[0] + 0.5 * cx + 0.25 * b[0], 0.25 * a[1] + 0.5 * cy + 0.25 * b[1]
    dx, dy = _unitario(b[0] - a[0], b[1] - a[1])
    muestras = tuple(_en_cuadratica(a, (cx, cy), fin, k / PUNTOS_DE_MUESTRA) for k in range(PUNTOS_DE_MUESTRA + 1))
    return _Flecha(Curva(puntos, color, grosor, arista, resaltada), _punta(b[0], b[1], tx, ty, color),
                   (mx, my), (-dy, dx), muestras)


def _en_cubica(a, c1, c2, b, t):
    u = 1 - t
    return (u ** 3 * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * b[0],
            u ** 3 * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * b[1])


def _geometria_de_ciclo(estado, p, r, resaltada, theta):
    """Ciclo cúbico que sale del círculo en la dirección theta (en el dibujo clásico, theta = -90°: arriba)."""
    ox, oy = math.cos(theta), math.sin(theta)       # hacia afuera
    px, py = -oy, ox                                # perpendicular

    def punto(lado, fuera):
        return (p[0] + ox * fuera * r + px * lado * r, p[1] + oy * fuera * r + py * lado * r)
    a, c1, c2, b = punto(-0.5, 0.866), punto(-1.15, 2.7), punto(1.15, 2.7), punto(0.5, 0.866)
    tx, ty = _unitario(b[0] - c2[0], b[1] - c2[1])
    color = RESALTADO if resaltada else TRAZO
    grosor = 3.0 if resaltada else 1.6
    fin = (b[0] - tx * 9.0, b[1] - ty * 9.0)
    muestras = tuple(_en_cubica(a, c1, c2, fin, k / PUNTOS_DE_MUESTRA) for k in range(PUNTOS_DE_MUESTRA + 1))
    medio = (p[0] + ox * (r * 2.1 + 12.0), p[1] + oy * (r * 2.1 + 12.0))
    return _Flecha(Curva((a, c1, c2, fin), color, grosor, (estado, estado), resaltada), _punta(b[0], b[1], tx, ty, color),
                   medio, (ox, oy), muestras)


def _angulo_de_ciclo(estado, pos, radios, aristas, curvaturas, ajenas):
    """Ángulo (radianes, y hacia abajo) con que sale el ciclo de `estado`.

    Se elige el que más se aparta de las flechas que llegan o salen del estado (basta con 90°) y, entre los
    que se apartan igual, el más despejado de las demás flechas y de los demás estados; a igualdad, hacia arriba.
    """
    incidentes = []
    for (d, h) in aristas:
        if d == h or estado not in (d, h):
            continue
        otro = h if d == estado else d
        base = math.atan2(pos[otro][1] - pos[estado][1], pos[otro][0] - pos[estado][0])
        c = curvaturas.get((d, h), 0.0)
        if c:
            ux, uy = _unitario(pos[h][0] - pos[d][0], pos[h][1] - pos[d][1])
            cx, cy = (pos[d][0] + pos[h][0]) / 2 - uy * c, (pos[d][1] + pos[h][1]) / 2 + ux * c
            base = math.atan2(cy - pos[estado][1], cx - pos[estado][0])
        incidentes.append(base)
    candidatos = [-math.pi / 2 + k * math.pi / 4 for k in range(8)]
    r = radios[estado]

    def separacion(theta):
        return min((abs(math.remainder(theta - b, 2 * math.pi)) for b in incidentes), default=math.pi)

    def despeje(theta):
        g = _geometria_de_ciclo(estado, pos[estado], r, False, theta)
        puntos = list(g.muestras) + [g.medio]
        menor = 200.0
        for punto in puntos:
            for otro in ajenas:
                menor = min(menor, _distancia(punto, otro))
            for q, c in pos.items():
                if q != estado:
                    menor = min(menor, _distancia(punto, c) - radios[q])
        return menor

    return max(candidatos, key=lambda t: (round(min(separacion(t), math.pi / 2), 3),
                                          round(min(despeje(t), 40.0), 1), t == -math.pi / 2))


def _medidas_de_etiqueta(texto):
    """(ancho, alto) de la caja de una etiqueta; las de varias líneas (autómatas de pila) crecen hacia abajo."""
    lineas = texto.split("\n")
    return 8.0 * max(len(x) for x in lineas) + 8.0, (20.0 if len(lineas) == 1 else 17.0 * len(lineas) + 4.0)


def _caja_de_etiqueta(centro, texto):
    ancho, alto = _medidas_de_etiqueta(texto)
    return (centro[0] - ancho / 2, centro[1] - alto / 2, centro[0] + ancho / 2, centro[1] + alto / 2)


def _caja_choca_punto(caja, p, margen=3.0):
    return caja[0] - margen <= p[0] <= caja[2] + margen and caja[1] - margen <= p[1] <= caja[3] + margen


def _cajas_se_cruzan(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def _caja_choca_circulo(caja, centro, radio):
    cx = min(max(centro[0], caja[0]), caja[2])
    cy = min(max(centro[1], caja[1]), caja[3])
    return _distancia((cx, cy), centro) < radio + 3.0


def _candidatos_de_etiqueta(arista, flecha, medidas=None):
    """Centros posibles de la etiqueta, del preferido al menos preferido.

    `medidas` = (ancho, alto) de la caja de una etiqueta grande (la de un autómata de pila, de varias líneas): la
    etiqueta se aparta de la flecha lo que mide su caja en la dirección en que se aparta."""
    mx, my = flecha.medio
    nx, ny = flecha.normal
    if medidas is None:
        extra = 0.0
        base = 14.0
    else:
        semi = abs(nx) * medidas[0] / 2 + abs(ny) * medidas[1] / 2
        extra = max(0.0, semi - 10.0)
        base = max(14.0, semi + 4.0)
    if arista[0] == arista[1]:                       # ciclo: hacia afuera y, si no cabe, hacia los lados
        px, py = -ny, nx
        lado = 24 if medidas is None else 24 + medidas[0] / 3
        return [(mx + nx * (a + extra) + px * l, my + ny * (a + extra) + py * l) for a, l in
                ((0, 0), (10, 0), (20, 0), (0, lado), (0, -lado), (10, lado + 2), (10, -lado - 2), (30, 0))]
    return [(mx + nx * d, my + ny * d) for d in (base, -base, base + 12, -base - 12, base + 24, -base - 24, base + 38, -base - 38)]


def _poner_etiquetas(pedidos, flechas, pos, radios, grande=False):
    """Elige dónde va cada etiqueta: la más cerca de su flecha que no tape otra flecha, otro estado ni otra etiqueta."""
    colocadas = []
    resultado = {}
    for arista, texto, flecha in pedidos:
        ajenas = [p for otra, f in flechas.items() if otra != arista for p in f.muestras]
        candidatos = _candidatos_de_etiqueta(arista, flecha, _medidas_de_etiqueta(texto) if "\n" in texto or grande else None)
        elegida = None
        for centro in candidatos:
            caja = _caja_de_etiqueta(centro, texto)
            if (not any(_caja_choca_punto(caja, p) for p in ajenas)
                    and not any(_cajas_se_cruzan(caja, c) for c in colocadas)
                    and not any(_caja_choca_circulo(caja, pos[q], radios[q]) for q in pos)):
                elegida = (centro, caja)
                break
        if elegida is None:                          # no hubo sitio libre: la posición preferida
            elegida = (candidatos[0], _caja_de_etiqueta(candidatos[0], texto))
        colocadas.append(elegida[1])
        resultado[arista] = elegida[0]
    return resultado


# ---------------------------------------------------------------------------
# Escena completa
# ---------------------------------------------------------------------------

def _formas_de_estado(automata, q, p, r, activo):
    relleno = ACTIVO_RELLENO if activo else RELLENO
    trazo = ACTIVO_TRAZO if activo else TRAZO
    grosor = 3.2 if activo else 1.8
    formas = [Circulo(p[0], p[1], r, relleno, trazo, grosor, estado=q, activo=activo)]
    if automata.es_aceptacion(q):
        formas.append(Circulo(p[0], p[1], r - 5.0, None, trazo, grosor))
    formas.append(Texto(p[0], p[1], q, tamano_de_letra(q), TEXTO, estado=q))
    if q == automata.inicial:
        formas.append(Curva(((p[0] - r - 48.0, p[1]), (p[0] - r - 11.0, p[1])), TRAZO, 1.8))
        formas.append(_punta(p[0] - r - 2.0, p[1], 1.0, 0.0, TRAZO))
    return formas


def escena(automata, posiciones=None, activos=(), resaltadas=()):
    """Todas las formas del diagrama.

    posiciones: {estado: (x, y)}; si falta, `posiciones_de_lienzo(automata)`.
    activos: estados que se pintan como activos (los del paso actual de la simulación).
    resaltadas: transiciones (desde, lee, hacia) que se pintan en destacado (las del paso actual).
    """
    radios = radios_de(automata)
    pos = posiciones if posiciones is not None else posiciones_de_lienzo(automata)
    activos = set(activos)
    marcadas = {(d, h) for d, _, h in resaltadas}
    aristas = _aristas(automata)
    curvaturas = _curvaturas(aristas, pos, radios)
    flechas = {}
    for (d, h) in aristas:
        if d != h:
            flechas[(d, h)] = _geometria_de_flecha(pos[d], radios[d], pos[h], radios[h], curvaturas[(d, h)],
                                                   (d, h) in marcadas, (d, h))
    todas_las_muestras = [p for f in flechas.values() for p in f.muestras]
    for (d, h) in aristas:
        if d == h:
            incidentes = {(a, b) for (a, b) in flechas if d in (a, b)}
            ajenas = [p for k, f in flechas.items() if k not in incidentes for p in f.muestras]
            theta = _angulo_de_ciclo(d, pos, radios, aristas, curvaturas, ajenas)
            flechas[(d, d)] = _geometria_de_ciclo(d, pos[d], radios[d], (d, d) in marcadas, theta)
    separador = "\n" if es_de_pila(automata) else ","
    pedidos = [(a, separador.join(simbolos), flechas[a]) for a, simbolos in aristas.items()]
    lugares = _poner_etiquetas(pedidos, flechas, pos, radios, grande=es_de_pila(automata))
    formas = []
    for arista, texto, f in pedidos:
        resaltada = arista in marcadas
        formas.extend([f.curva, f.punta])
        centro = lugares[arista]
        formas.append(Texto(centro[0], centro[1], texto, 14.0, RESALTADO if resaltada else ETIQUETA,
                            negrita=resaltada, arista=arista))
    for q in automata.estados:
        formas.extend(_formas_de_estado(automata, q, pos[q], radios[q], q in activos))
    ancho, alto = tamano_del_lienzo(pos, radios)
    return Escena(tuple(formas), ancho, alto)


# ---------------------------------------------------------------------------
# Simulación gráfica
# ---------------------------------------------------------------------------

class SimulacionGrafica:
    """Recorre una cadena símbolo por símbolo sobre un autómata, hacia adelante y hacia atrás.

    No calcula el recorrido por su cuenta: usa `Automata.simular` (el mismo de las prácticas anteriores) y solo
    lleva el índice del paso que se muestra. En el paso k el autómata ya leyó los primeros k símbolos.
    """

    def __init__(self, automata, cadena):
        self.automata = automata
        self.cadena = cadena
        self.recorrido = automata.simular(cadena)
        self.k = 0

    @property
    def pasos(self):
        return self.recorrido.pasos

    @property
    def ultimo(self):
        return len(self.pasos) - 1

    def ir_a(self, k):
        self.k = max(0, min(self.ultimo, k))
        return self.k

    def siguiente(self):
        return self.ir_a(self.k + 1)

    def anterior(self):
        return self.ir_a(self.k - 1)

    def al_inicio(self):
        return self.ir_a(0)

    def al_final(self):
        return self.ir_a(self.ultimo)

    def activos(self, k=None):
        """Estados activos tras k símbolos (un solo estado en un AFD, un conjunto en un AFN)."""
        return frozenset(self.pasos[self.k if k is None else k].conjunto)

    def transiciones_usadas(self, k=None):
        """Transiciones (desde, lee, hacia) que se usaron para llegar al paso k, incluidas las λ."""
        return tuple(self.pasos[self.k if k is None else k].tomadas)

    def leida(self, k=None):
        """Parte de la cadena ya leída en el paso k."""
        k = self.k if k is None else k
        return "".join(p.simbolo for p in self.pasos[1:k + 1])

    def por_leer(self, k=None):
        return self.cadena[len(self.leida(k)):]

    @property
    def terminada(self):
        return self.k == self.ultimo

    @property
    def aceptada(self):
        """Veredicto final (solo tiene sentido cuando `terminada`): True si el autómata acepta la cadena."""
        return self.recorrido.aceptada

    def secuencia_de_activos(self):
        """Estados activos de cada paso, de 0 al último: es lo que se resalta al avanzar de principio a fin."""
        return [self.activos(k) for k in range(len(self.pasos))]

    def escena(self, posiciones=None):
        """Escena del paso actual: estados activos y transiciones usadas resaltados."""
        return escena(self.automata, posiciones, self.activos(), self.transiciones_usadas())


# ---------------------------------------------------------------------------
# Simulación gráfica de un autómata de pila (Práctica 6)
# ---------------------------------------------------------------------------

class SimulacionPila:
    """Recorre, paso a paso y en los dos sentidos, un camino del cómputo de un autómata de pila con una cadena.

    No calcula el cómputo por su cuenta: usa `AutomataPila.ejecutar` (pila.py), que explora todas las
    configuraciones (estado, entrada pendiente, pila), también con transiciones λ y con varias transiciones
    aplicables a la vez. Aquí solo se lleva:

    * el **camino** que se muestra (por omisión, el que acepta y es más corto; si ninguno acepta, el que más
      entrada consumió); con `usar_camino` se cambia a otro de los que hay;
    * el **paso** `k` de ese camino: la configuración tras k transiciones.

    En cada paso se pueden consultar el estado, la entrada pendiente, el tope y la pila completa, la transición
    que se usó para llegar y todas las configuraciones distintas a las que llega el autómata en ese número de
    pasos (`configuraciones_del_paso`), que es como se distinguen cuando hay varias transiciones aplicables.
    """

    def __init__(self, automata, cadena):
        self.automata = automata
        self.cadena = cadena
        self.computo = automata.ejecutar(cadena)
        self.caminos = self.computo.caminos()
        self.indice_de_camino = 0
        self.k = 0

    # ------------------------------------------------------------------ camino y paso
    @property
    def camino(self):
        return self.caminos[self.indice_de_camino]

    @property
    def pasos(self):
        return self.camino.nodos

    @property
    def ultimo(self):
        return len(self.pasos) - 1

    def usar_camino(self, i):
        """Cambia al camino número i (empezando en 0) y vuelve al principio."""
        self.indice_de_camino = max(0, min(len(self.caminos) - 1, i))
        self.k = 0
        return self.indice_de_camino

    def ir_a(self, k):
        self.k = max(0, min(self.ultimo, k))
        return self.k

    def siguiente(self):
        return self.ir_a(self.k + 1)

    def anterior(self):
        return self.ir_a(self.k - 1)

    def al_inicio(self):
        return self.ir_a(0)

    def al_final(self):
        return self.ir_a(self.ultimo)

    @property
    def terminada(self):
        return self.k == self.ultimo

    # ------------------------------------------------------------------ lo que se ve en cada paso
    def nodo(self, k=None):
        return self.pasos[self.k if k is None else k]

    def configuracion(self, k=None):
        return self.nodo(k).configuracion

    def estado(self, k=None):
        return self.configuracion(k).estado

    def por_leer(self, k=None):
        return self.configuracion(k).restante

    def leida(self, k=None):
        return self.cadena[:len(self.cadena) - len(self.por_leer(k))]

    def pila(self, k=None):
        """Contenido completo de la pila, con el tope a la derecha ('' si está vacía)."""
        return self.configuracion(k).pila

    def tope(self, k=None):
        return self.pila(k)[-1:]

    def transicion_usada(self, k=None):
        """Transición con la que se llegó al paso k (None en el paso 0)."""
        return self.nodo(k).transicion

    def activos(self, k=None):
        return frozenset({self.estado(k)})

    def transiciones_usadas(self, k=None):
        """Lo que se resalta en el dibujo: (desde, etiqueta, hacia) de la transición del paso k."""
        t = self.transicion_usada(k)
        return () if t is None else ((t.desde, t.etiqueta(), t.hacia),)

    def configuraciones_del_paso(self, k=None):
        """Todas las configuraciones distintas a las que se llega en exactamente k transiciones (no solo las del
        camino que se muestra), en el orden en que se hallaron."""
        k = self.k if k is None else k
        if k >= len(self.computo.generaciones):
            return []
        return [self.computo.nodos[i].configuracion for i in self.computo.generaciones[k]]

    def es_del_camino(self, configuracion, k=None):
        return configuracion == self.configuracion(k)

    # ------------------------------------------------------------------ resultado
    @property
    def aceptada(self):
        """Veredicto final de la cadena: True si algún recorrido la acepta."""
        return self.computo.aceptada

    @property
    def camino_acepta(self):
        """True si el camino que se muestra termina en una configuración que acepta."""
        return self.camino.aceptado

    def motivo_de_final(self):
        """Por qué termina el camino que se muestra (se usa cuando `terminada`)."""
        from pila import ESTADO_FINAL, texto_de_pila
        a, c = self.automata, self.configuracion(self.ultimo)
        if self.camino_acepta:
            if a.criterio == ESTADO_FINAL:
                return f"consumió toda la cadena y el estado {c.estado} es final"
            return "consumió toda la cadena y la pila quedó vacía"
        if c.restante:
            return f"se bloquea en {c.estado} con «{c.restante}» sin leer: ninguna transición aplica con el tope {self.tope(self.ultimo) or LAMBDA}"
        if a.criterio == ESTADO_FINAL:
            return f"consumió toda la cadena, pero {c.estado} no es un estado final"
        return f"consumió toda la cadena, pero la pila no quedó vacía ({texto_de_pila(c.pila)})"

    def escena(self, posiciones=None):
        """Escena del paso actual: el estado activo y la transición usada resaltados."""
        return escena(self.automata, posiciones, self.activos(), self.transiciones_usadas())
