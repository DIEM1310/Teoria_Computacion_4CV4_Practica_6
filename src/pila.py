"""Autómatas de pila (Práctica 6): definición, operaciones sobre la pila y ejecución con no determinismo.

Este módulo NO depende de Flet ni de Tkinter: solo calcula. La interfaz (`app.py`) y el dibujo (`lienzo.py`)
lo usan, y las pruebas con pytest lo ejercitan sin abrir ninguna ventana.

Un autómata de pila es la séptuple (Q, Σ, Γ, δ, q0, Z0, F). Aquí:

* Σ (`alfabeto`) y Γ (`alfabeto_pila`) son conjuntos de símbolos de un solo carácter; Z0 (`fondo`) es el símbolo
  con el que empieza la pila (en JFLAP es la «Z»; en la Lista 5 es α₀).
* Una transición δ(desde, lee, retira) = (hacia, apila) se escribe como en JFLAP: `lee, retira / apila`.
  `lee` es un símbolo de Σ o λ (no consume entrada), `retira` es lo que se quita del tope (λ = no se mira ni se
  quita nada) y `apila` es lo que se coloca. En `retira` y en `apila` la **primera letra es la del tope**:
  `a, Z / YZ` quita la Z y deja Y encima de Z, es decir, solo apila una Y.
* La pila se escribe **con el tope a la derecha** (como el Anexo 1 del enunciado): `XYY` tiene la X en el
  fondo y una Y encima. La pila vacía se escribe λ.
* Criterio de aceptación: `ESTADO_FINAL` (la cadena se consume y el estado es de F) o `PILA_VACIA` (la
  cadena se consume y la pila queda vacía, con cualquier estado).

La aceptación exige consumir **toda** la cadena y cumplir el criterio en **al menos un** recorrido: `ejecutar`
explora, en anchura, todas las configuraciones (estado, entrada pendiente, pila) a las que se llega, también
con transiciones λ y con varias transiciones aplicables a la vez, sin repetir configuraciones iguales.
"""

from dataclasses import dataclass

from lenguajes import LAMBDA

ESTADO_FINAL = "estado_final"
PILA_VACIA = "pila_vacia"
CRITERIOS = {ESTADO_FINAL: "Por estado final", PILA_VACIA: "Por pila vacía"}
FONDO = "Z"
LIMITE_CONFIGURACIONES = 20_000     # configuraciones que se exploran como máximo en una ejecución
LIMITE_PILA = 400                   # altura máxima de la pila (un λ que apila sin parar no termina nunca)
LIMITE_CAMINOS = 100                # caminos que se enumeran como máximo


class AutomataPilaInvalido(ValueError):
    """La definición del autómata de pila es incorrecta."""


# ---------------------------------------------------------------------------
# Operaciones sobre la pila
# ---------------------------------------------------------------------------

def tope(pila):
    """Símbolo del tope ('' si la pila está vacía)."""
    return pila[-1] if pila else ""


def puede_retirar(pila, retira):
    """True si `retira` (la primera letra es la del tope) coincide con lo que hay arriba de la pila.
    `retira` vacío (λ) siempre se puede."""
    return pila.endswith(retira[::-1]) if retira else True


def aplicar_a_pila(pila, retira, apila):
    """Pila que resulta de quitar `retira` del tope y colocar `apila` (la primera letra queda en el tope)."""
    if not puede_retirar(pila, retira):
        raise AutomataPilaInvalido(f"No se puede retirar «{retira}» de la pila «{pila or LAMBDA}».")
    base = pila[:len(pila) - len(retira)] if retira else pila
    return base + apila[::-1]


def texto_de_pila(pila):
    """La pila como se muestra: el tope a la derecha y λ si está vacía."""
    return pila if pila else LAMBDA


# ---------------------------------------------------------------------------
# Transiciones y configuraciones
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TransicionPila:
    desde: str
    lee: str          # "" = λ
    retira: str       # "" = λ; la primera letra es la del tope
    hacia: str
    apila: str        # "" = λ; la primera letra queda en el tope

    def etiqueta(self):
        """`lee, retira / apila`, con λ para lo vacío (la etiqueta de la flecha en el dibujo)."""
        return f"{self.lee or LAMBDA}, {self.retira or LAMBDA} / {self.apila or LAMBDA}"

    def operacion(self):
        """La operación sobre la pila al estilo del Anexo 1: push(Y), pop(Y) o nop."""
        r, p = self.retira, self.apila
        if r == p:
            return "nop"
        if r and p.endswith(r):                       # se conserva lo retirado y se apila encima
            return ", ".join(f"push({c})" for c in reversed(p[:len(p) - len(r)]))
        partes = [f"pop({c})" for c in r] + [f"push({c})" for c in reversed(p)]
        return ", ".join(partes)

    def texto(self):
        return f"δ({self.desde}, {self.lee or LAMBDA}, {self.retira or LAMBDA}) = ({self.hacia}, {self.apila or LAMBDA})"

    def como_tupla(self):
        return (self.desde, self.lee, self.retira, self.hacia, self.apila)


@dataclass(frozen=True)
class Configuracion:
    """Descripción instantánea (q, entrada pendiente, pila); la pila con el tope a la derecha."""
    estado: str
    restante: str
    pila: str

    def texto(self):
        return f"({self.estado}, {self.restante or LAMBDA}, {texto_de_pila(self.pila)})"


@dataclass
class Nodo:
    """Una configuración del cómputo, con la transición que llevó a ella desde la de `padre`."""
    configuracion: Configuracion
    padre: int | None
    transicion: TransicionPila | None
    generacion: int


@dataclass(frozen=True)
class Camino:
    """Un recorrido maximal del cómputo, de la configuración inicial a una hoja o a una aceptante."""
    nodos: tuple              # Nodo, de la configuración inicial a la última
    aceptado: bool
    indices: tuple            # índice de cada nodo en `Computo.nodos`


@dataclass
class Computo:
    """Todas las configuraciones a las que llega el autómata con una cadena (árbol de cómputo)."""
    cadena: str
    criterio: str
    nodos: list
    generaciones: list                  # generaciones[k] = índices de los nodos a los que se llega en k pasos
    aceptantes: list                    # índices de los nodos que cumplen la aceptación
    truncado: bool = False              # se alcanzó un límite y puede haber configuraciones sin explorar
    finales: frozenset = frozenset()

    @property
    def aceptada(self):
        return bool(self.aceptantes)

    def camino_a(self, indice):
        """Nodos desde la configuración inicial hasta el nodo `indice`."""
        pila_de_indices = []
        while indice is not None:
            pila_de_indices.append(indice)
            indice = self.nodos[indice].padre
        pila_de_indices.reverse()
        return tuple(pila_de_indices)

    def caminos(self, maximo=LIMITE_CAMINOS):
        """Recorridos maximales: los que terminan en una configuración aceptante (primero, los más cortos) y
        los que terminan en una configuración sin sucesoras (primero, los que más entrada consumieron)."""
        con_hijos = {n.padre for n in self.nodos if n.padre is not None}
        aceptantes = set(self.aceptantes)
        hojas = [i for i in range(len(self.nodos)) if i not in con_hijos and i not in aceptantes]
        hojas.sort(key=lambda i: (len(self.nodos[i].configuracion.restante), -self.nodos[i].generacion, i))
        elegidos = (sorted(aceptantes, key=lambda i: (self.nodos[i].generacion, i)) + hojas)[:maximo]
        salida = []
        for i in elegidos:
            indices = self.camino_a(i)
            salida.append(Camino(tuple(self.nodos[k] for k in indices), i in aceptantes, indices))
        return salida

    def veredicto(self):
        """(corto, motivo) del resultado global."""
        if self.aceptada:
            n = self.nodos[self.aceptantes[0]].configuracion
            if self.criterio == ESTADO_FINAL:
                return "Aceptada", f"se consumió toda la cadena y se llegó al estado final {n.estado}"
            return "Aceptada", "se consumió toda la cadena y la pila quedó vacía"
        extra = " (se alcanzó el límite de configuraciones: el resultado puede estar incompleto)" if self.truncado else ""
        return "Rechazada", (f"ninguna de las {len(self.nodos)} configuraciones alcanzables consume toda la cadena "
                             f"y cumple el criterio{extra}")


# ---------------------------------------------------------------------------
# El autómata
# ---------------------------------------------------------------------------

def _validar_simbolo(simbolo):
    if not isinstance(simbolo, str) or len(simbolo) != 1 or simbolo.isspace():
        raise AutomataPilaInvalido(f"Cada símbolo debe ser un solo carácter visible: {simbolo!r}.")
    if simbolo == LAMBDA:
        raise AutomataPilaInvalido(f"«{LAMBDA}» no puede ser un símbolo: se reserva para lo vacío.")


def _validar_nombre(nombre):
    if not isinstance(nombre, str) or not nombre or nombre != nombre.strip() or "\n" in nombre:
        raise AutomataPilaInvalido(f"Nombre de estado no válido: {nombre!r}.")


def _texto_de_simbolos(texto):
    """'λ' o '' es la cadena vacía; si no, la misma cadena."""
    return "" if texto in ("", LAMBDA) else texto


class AutomataPila:
    """Autómata de pila (Q, Σ, Γ, δ, q0, Z0, F) editable y no determinista."""

    def __init__(self, alfabeto=(), alfabeto_pila=(), estados=(), inicial=None, finales=(), transiciones=(),
                 fondo=FONDO, criterio=ESTADO_FINAL, nombre=""):
        self.nombre = nombre
        self.alfabeto = []
        self.alfabeto_pila = []
        self.estados = []
        self.inicial = None
        self._finales = set()
        self._trans = []                  # TransicionPila, sin repetidas, en el orden en que se agregaron
        self.posiciones = {}              # estado -> (x, y); solo sirve para dibujar
        _validar_simbolo(fondo)
        self.fondo = fondo
        self.criterio = ESTADO_FINAL
        self.establecer_criterio(criterio)
        for s in alfabeto:
            self.agregar_simbolo(s)
        self.agregar_simbolo_de_pila(fondo)
        for s in alfabeto_pila:
            if s not in self.alfabeto_pila:
                self.agregar_simbolo_de_pila(s)
        for q in estados:
            self.agregar_estado(q)
        if inicial is not None:
            self.establecer_inicial(inicial)
        for q in finales:
            self.marcar_final(q)
        for t in transiciones:
            self.agregar_transicion(*t)

    # ------------------------- edición -------------------------

    def agregar_simbolo(self, simbolo):
        _validar_simbolo(simbolo)
        if simbolo in self.alfabeto:
            raise AutomataPilaInvalido(f"El símbolo «{simbolo}» ya está en el alfabeto de entrada.")
        self.alfabeto.append(simbolo)

    def agregar_simbolo_de_pila(self, simbolo):
        _validar_simbolo(simbolo)
        if simbolo in self.alfabeto_pila:
            raise AutomataPilaInvalido(f"El símbolo «{simbolo}» ya está en el alfabeto de pila.")
        self.alfabeto_pila.append(simbolo)

    def quitar_simbolo(self, simbolo):
        """Quita el símbolo de Σ y las transiciones que lo leen."""
        if simbolo not in self.alfabeto:
            raise AutomataPilaInvalido(f"El símbolo «{simbolo}» no está en el alfabeto de entrada.")
        self.alfabeto.remove(simbolo)
        self._trans = [t for t in self._trans if t.lee != simbolo]

    def quitar_simbolo_de_pila(self, simbolo):
        """Quita el símbolo de Γ y las transiciones que lo retiran o lo apilan. El de fondo no se puede quitar."""
        if simbolo not in self.alfabeto_pila:
            raise AutomataPilaInvalido(f"El símbolo «{simbolo}» no está en el alfabeto de pila.")
        if simbolo == self.fondo:
            raise AutomataPilaInvalido(f"«{simbolo}» es el símbolo inicial de la pila y no se puede quitar.")
        self.alfabeto_pila.remove(simbolo)
        self._trans = [t for t in self._trans if simbolo not in t.retira and simbolo not in t.apila]

    def establecer_fondo(self, simbolo):
        """Cambia el símbolo inicial de la pila (lo agrega a Γ si hace falta)."""
        _validar_simbolo(simbolo)
        if simbolo not in self.alfabeto_pila:
            self.alfabeto_pila.append(simbolo)
        self.fondo = simbolo

    def establecer_criterio(self, criterio):
        if criterio not in CRITERIOS:
            raise AutomataPilaInvalido(f"Criterio de aceptación desconocido: {criterio!r}. "
                                       f"Se esperaba «{ESTADO_FINAL}» o «{PILA_VACIA}».")
        self.criterio = criterio

    def _exigir_estado(self, estado):
        if estado not in self.estados:
            raise AutomataPilaInvalido(f"El estado «{estado}» no existe.")

    def agregar_estado(self, nombre, inicial=False, final=False):
        _validar_nombre(nombre)
        if nombre in self.estados:
            raise AutomataPilaInvalido(f"El estado «{nombre}» ya existe.")
        self.estados.append(nombre)
        if inicial:
            self.inicial = nombre
        if final:
            self._finales.add(nombre)

    def quitar_estado(self, nombre):
        """Quita el estado y las transiciones que entran o salen de él."""
        self._exigir_estado(nombre)
        self.estados.remove(nombre)
        self._finales.discard(nombre)
        self.posiciones.pop(nombre, None)
        if self.inicial == nombre:
            self.inicial = None
        self._trans = [t for t in self._trans if nombre not in (t.desde, t.hacia)]

    def renombrar_estado(self, viejo, nuevo):
        self._exigir_estado(viejo)
        if viejo == nuevo:
            return
        _validar_nombre(nuevo)
        if nuevo in self.estados:
            raise AutomataPilaInvalido(f"El estado «{nuevo}» ya existe.")
        self.estados[self.estados.index(viejo)] = nuevo
        if self.inicial == viejo:
            self.inicial = nuevo
        if viejo in self._finales:
            self._finales.discard(viejo)
            self._finales.add(nuevo)
        if viejo in self.posiciones:
            self.posiciones[nuevo] = self.posiciones.pop(viejo)
        cambiar = lambda q: nuevo if q == viejo else q          # noqa: E731
        self._trans = [TransicionPila(cambiar(t.desde), t.lee, t.retira, cambiar(t.hacia), t.apila) for t in self._trans]

    def establecer_inicial(self, nombre):
        self._exigir_estado(nombre)
        self.inicial = nombre

    def marcar_final(self, nombre, valor=True):
        self._exigir_estado(nombre)
        if valor:
            self._finales.add(nombre)
        else:
            self._finales.discard(nombre)

    def agregar_transicion(self, desde, lee, retira, hacia, apila):
        """Agrega δ(desde, lee, retira) = (hacia, apila). `lee`, `retira` y `apila` pueden ser "" (λ)."""
        lee, retira, apila = _texto_de_simbolos(lee), _texto_de_simbolos(retira), _texto_de_simbolos(apila)
        self._exigir_estado(desde)
        self._exigir_estado(hacia)
        if len(lee) > 1:
            raise AutomataPilaInvalido(f"Una transición lee un símbolo o λ; «{lee}» tiene varios.")
        if lee and lee not in self.alfabeto:
            raise AutomataPilaInvalido(f"El símbolo «{lee}» no está en el alfabeto de entrada.")
        for c in retira + apila:
            if c not in self.alfabeto_pila:
                raise AutomataPilaInvalido(f"El símbolo «{c}» no está en el alfabeto de pila.")
        t = TransicionPila(desde, lee, retira, hacia, apila)
        if t not in self._trans:
            self._trans.append(t)
        return t

    def quitar_transicion(self, transicion):
        if transicion not in self._trans:
            raise AutomataPilaInvalido("Esa transición no existe.")
        self._trans.remove(transicion)

    def copiar(self):
        c = AutomataPila(nombre=self.nombre, fondo=self.fondo, criterio=self.criterio)
        c.alfabeto = list(self.alfabeto)
        c.alfabeto_pila = list(self.alfabeto_pila)
        c.estados = list(self.estados)
        c.inicial = self.inicial
        c._finales = set(self._finales)
        c._trans = list(self._trans)
        c.posiciones = dict(self.posiciones)
        return c

    # ------------------------- consulta -------------------------

    @property
    def finales(self):
        return frozenset(self._finales)

    def es_final(self, estado):
        return estado in self._finales

    def es_aceptacion(self, estado):
        """Lo que dibuja el lienzo como doble círculo: un estado final, cuando el criterio es por estado final.
        Con el criterio de pila vacía los estados finales no cuentan y no se dibuja ninguno doble."""
        return self.criterio == ESTADO_FINAL and estado in self._finales

    def transiciones(self):
        return list(self._trans)

    def transiciones_desde(self, estado):
        return [t for t in self._trans if t.desde == estado]

    def etiquetas_de_aristas(self):
        """[(desde, etiqueta, hacia)] de cada transición, para el dibujo."""
        return [(t.desde, t.etiqueta(), t.hacia) for t in self._trans]

    def tiene_lambda(self):
        return any(not t.lee for t in self._trans)

    def es_determinista(self):
        """Determinista: de cada configuración sale a lo más una transición. Se revisan los pares de
        transiciones del mismo estado que pueden aplicarse a la vez (misma lectura o una de ellas λ, y retiros
        compatibles: uno es prefijo del otro)."""
        return self.motivo_no_determinista() is None

    def motivo_no_determinista(self):
        for i, a in enumerate(self._trans):
            for b in self._trans[i + 1:]:
                if a.desde != b.desde:
                    continue
                misma_lectura = a.lee == b.lee or not a.lee or not b.lee
                compatibles = a.retira.startswith(b.retira) or b.retira.startswith(a.retira)
                if misma_lectura and compatibles:
                    return f"{a.texto()} y {b.texto()} pueden aplicarse a la vez."
        return None

    def validar(self):
        """Lista de lo que falta para poder simular (vacía si está completo)."""
        problemas = []
        if not self.estados:
            problemas.append("No hay estados.")
        if self.inicial is None:
            problemas.append("Falta el estado inicial.")
        if self.criterio == ESTADO_FINAL and not self._finales:
            problemas.append("El criterio es por estado final y no hay ningún estado final.")
        return problemas

    def _exigir_valido(self):
        problemas = self.validar()
        if problemas:
            raise AutomataPilaInvalido(" ".join(problemas))

    def __eq__(self, otro):
        if not isinstance(otro, AutomataPila):
            return NotImplemented
        return (self.alfabeto == otro.alfabeto and sorted(self.alfabeto_pila) == sorted(otro.alfabeto_pila)
                and self.estados == otro.estados and self.inicial == otro.inicial
                and self._finales == otro._finales and self.fondo == otro.fondo and self.criterio == otro.criterio
                and sorted(t.como_tupla() for t in self._trans) == sorted(t.como_tupla() for t in otro._trans))

    __hash__ = None

    def __repr__(self):
        return (f"AutomataPila({self.nombre!r}, estados={self.estados}, inicial={self.inicial!r}, "
                f"finales={sorted(self._finales)}, criterio={self.criterio!r}, {len(self._trans)} transiciones)")

    # ------------------------- ejecución -------------------------

    def _validar_cadena(self, w):
        for c in w:
            if c not in self.alfabeto:
                raise AutomataPilaInvalido(f"El símbolo «{c}» de la cadena no está en el alfabeto de entrada.")

    def acepta_configuracion(self, c):
        """La cadena se consumió y se cumple el criterio de aceptación."""
        if c.restante:
            return False
        return c.estado in self._finales if self.criterio == ESTADO_FINAL else not c.pila

    def configuracion_inicial(self, w):
        return Configuracion(self.inicial, w, self.fondo)

    def sucesoras(self, c):
        """[(transición, configuración)] a las que se llega en un paso desde `c`."""
        salida = []
        for t in self.transiciones_desde(c.estado):
            if t.lee and not c.restante.startswith(t.lee):
                continue
            if not puede_retirar(c.pila, t.retira):
                continue
            salida.append((t, Configuracion(t.hacia, c.restante[len(t.lee):], aplicar_a_pila(c.pila, t.retira, t.apila))))
        return salida

    def ejecutar(self, w):
        """Explora en anchura todas las configuraciones a las que se llega con la cadena `w`.

        Las configuraciones iguales (mismo estado, entrada pendiente y pila) se cuentan una vez. Si la pila
        crece por encima de LIMITE_PILA o se exploran más de LIMITE_CONFIGURACIONES, se detiene la exploración
        y `Computo.truncado` queda en True."""
        self._exigir_valido()
        self._validar_cadena(w)
        inicial = self.configuracion_inicial(w)
        nodos = [Nodo(inicial, None, None, 0)]
        vistos = {inicial}
        generaciones = [[0]]
        truncado = False
        frontera = [0]
        while frontera and not truncado:
            nueva = []
            for i in frontera:
                for t, c in self.sucesoras(nodos[i].configuracion):
                    if len(c.pila) > LIMITE_PILA or len(nodos) >= LIMITE_CONFIGURACIONES:
                        truncado = True
                        continue
                    if c in vistos:
                        continue
                    vistos.add(c)
                    nodos.append(Nodo(c, i, t, len(generaciones)))
                    nueva.append(len(nodos) - 1)
            if nueva:
                generaciones.append(nueva)
            frontera = nueva
        aceptantes = [i for i, n in enumerate(nodos) if self.acepta_configuracion(n.configuracion)]
        return Computo(w, self.criterio, nodos, generaciones, aceptantes, truncado, self.finales)

    def acepta(self, w):
        return self.ejecutar(w).aceptada


# ---------------------------------------------------------------------------
# Texto de los recorridos (la tabla del Anexo 1 y las descripciones instantáneas)
# ---------------------------------------------------------------------------

def descripcion_de_nodo(nodo):
    """Qué ocurrió para llegar a este nodo, en una línea."""
    if nodo.transicion is None:
        return "Configuración inicial: la pila contiene solo el símbolo inicial."
    t = nodo.transicion
    leido = f"lee «{t.lee}»" if t.lee else "no lee nada (λ)"
    return f"{t.desde} → {t.hacia}: {leido}; {t.operacion()} ({t.etiqueta()})"


def filas_de_camino(camino):
    """[(estado, entrada pendiente, pila, operación)] de cada configuración de un camino, como el Anexo 1."""
    filas = []
    for n in camino.nodos if isinstance(camino, Camino) else camino:
        c = n.configuracion
        if n.transicion is None:
            operacion = "configuración inicial"
        else:
            operacion = n.transicion.operacion() + (f" al leer {n.transicion.lee}" if n.transicion.lee else " (transición λ)")
        filas.append((c.estado, c.restante or LAMBDA, texto_de_pila(c.pila), operacion))
    return filas


def tabla_de_camino(camino):
    """Texto en columnas de un camino: estado, entrada pendiente, pila y operación."""
    filas = [("Estado", "Entrada pendiente", "Pila", "Operación")] + filas_de_camino(camino)
    anchos = [max(len(f[i]) for f in filas) for i in range(3)]
    return "\n".join(f"{f[0]:<{anchos[0]}}  {f[1]:<{anchos[1]}}  {f[2]:<{anchos[2]}}  {f[3]}" for f in filas)


def descripciones_instantaneas(camino):
    """(q0, w, Z) ⊢ (q1, w', γ) ⊢ ... : la cadena de descripciones instantáneas de un camino."""
    nodos = camino.nodos if isinstance(camino, Camino) else camino
    return " ⊢ ".join(n.configuracion.texto() for n in nodos)


# ---------------------------------------------------------------------------
# Pila vacía ↔ estado final (construcciones estándar; ver Hopcroft, Motwani y Ullman, cap. 6)
# ---------------------------------------------------------------------------

def _nombre_libre(base, usados):
    nombre, i = base, 0
    while nombre in usados:
        i += 1
        nombre = f"{base}{i}"
    return nombre


def _simbolo_libre(usados, preferidos="WVUTSRQPOMLKJHGFEDCBA"):
    for c in preferidos:
        if c not in usados:
            return c
    raise AutomataPilaInvalido("No queda ningún símbolo libre para el fondo de la pila.")


def pila_vacia_a_estado_final(p, nombre=None):
    """R tal que R acepta por estado final exactamente lo que `p` acepta por pila vacía.

    Se agrega un estado inicial nuevo `s`, un estado final nuevo `f` y un símbolo de fondo nuevo (la Z de
    JFLAP): `s` coloca, debajo de lo que `p` considera su fondo, el nuevo fondo; si en algún momento `p` vacía su
    pila, solo queda el fondo nuevo y R pasa a `f`. El fondo de `p` se renombra a un símbolo libre (R conserva «Z»
    como símbolo inicial, que es el que usa JFLAP)."""
    nuevo_fondo = FONDO
    usados_en_pila = set(p.alfabeto_pila) - {p.fondo}
    if nuevo_fondo in usados_en_pila:
        raise AutomataPilaInvalido(f"«{nuevo_fondo}» ya se usa en el autómata como símbolo de pila corriente.")
    renombrado = _simbolo_libre(set(p.alfabeto_pila) | {nuevo_fondo})
    cambiar = lambda texto: "".join(renombrado if c == p.fondo else c for c in texto)      # noqa: E731
    s = _nombre_libre("s", p.estados)
    f = _nombre_libre("f", set(p.estados) | {s})
    r = AutomataPila(p.alfabeto, [c for c in usados_en_pila] + [renombrado, nuevo_fondo], [s] + list(p.estados) + [f],
                     s, [f], (), nuevo_fondo, ESTADO_FINAL, nombre or (p.nombre + "_estado_final"))
    r.agregar_transicion(s, "", nuevo_fondo, p.inicial, renombrado + nuevo_fondo)
    for t in p.transiciones():
        r.agregar_transicion(t.desde, t.lee, cambiar(t.retira), t.hacia, cambiar(t.apila))
    for q in p.estados:
        r.agregar_transicion(q, "", nuevo_fondo, f, nuevo_fondo)
    return r


def estado_final_a_pila_vacia(p, nombre=None):
    """R tal que R acepta por pila vacía exactamente lo que `p` acepta por estado final.

    Un estado nuevo `v` vacía la pila: desde cada estado final de `p`, una transición λ pasa a `v` y `v`
    retira todo lo que haya en la pila. Un estado inicial nuevo `s` y un fondo nuevo evitan que `p` vacíe la
    pila por su cuenta y deje a R aceptando una cadena que `p` rechaza."""
    nuevo_fondo = FONDO
    usados_en_pila = set(p.alfabeto_pila) - {p.fondo}
    if nuevo_fondo in usados_en_pila:
        raise AutomataPilaInvalido(f"«{nuevo_fondo}» ya se usa en el autómata como símbolo de pila corriente.")
    renombrado = _simbolo_libre(set(p.alfabeto_pila) | {nuevo_fondo})
    cambiar = lambda texto: "".join(renombrado if c == p.fondo else c for c in texto)      # noqa: E731
    s = _nombre_libre("s", p.estados)
    v = _nombre_libre("v", set(p.estados) | {s})
    r = AutomataPila(p.alfabeto, [c for c in usados_en_pila] + [renombrado, nuevo_fondo], [s] + list(p.estados) + [v],
                     s, [], (), nuevo_fondo, PILA_VACIA, nombre or (p.nombre + "_pila_vacia"))
    r.agregar_transicion(s, "", nuevo_fondo, p.inicial, renombrado + nuevo_fondo)
    for t in p.transiciones():
        r.agregar_transicion(t.desde, t.lee, cambiar(t.retira), t.hacia, cambiar(t.apila))
    for q in p.finales:
        r.agregar_transicion(q, "", "", v, "")
    for c in r.alfabeto_pila:
        r.agregar_transicion(v, "", c, v, "")
    return r
