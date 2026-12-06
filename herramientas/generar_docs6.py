"""Genera los documentos del Ejercicio 1 de la Práctica 6 en docs/practica6/:

  01-automatas-de-pila-jflap.md       ejercicios 345 a 351, 357 a 361 y los autómatas R de las figuras (diseño, transiciones,
                                      pruebas con JFLAP y procesamiento paso a paso de una cadena aceptada y una rechazada)
  02-descripciones-instantaneas.md    ejercicios 352 a 356 (descripciones instantáneas)

El documento 03 (simulador) y el 04 (Android) están escritos a mano.

Los datos salen de src/lista5_pila.py y src/pila.py (los mismos que usa el simulador) y de
evidencias/practica6/jflap_salida.txt (lo que dieron las clases de JFLAP 7.1: herramientas/jflap_practica6.js).

Uso, desde la raíz del repositorio:   python herramientas/generar_docs6.py
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import lista5_pila as L5  # noqa: E402
import pila as P  # noqa: E402

DESTINO = RAIZ / "docs" / "practica6"
SALIDA_JFLAP = RAIZ / "evidencias" / "practica6" / "jflap_salida.txt"
LAMBDA = "λ"

# Qué cadenas se recorren paso a paso en cada ejercicio: (aceptada, rechazada).
PASO_A_PASO = {
    "ej345": ("0011", "001"), "ej346": ("aabb", "abb"), "ej347": ("010", "0011"), "ej348": ("0011", "0110"),
    "ej349": ("abcc", "abccc"), "ej350": ("0010", "0110"), "ej351": ("ababbba", "abbba"),
    "ej355": ("000", "1011"), "ej356": ("0010001", "01"), "ej357": ("abba", "abaa"), "ej358": ("aabbbb", "aabbb"),
    "ej359": ("aabbc", "aabc"), "ej360": ("abba", "abaa"), "ej361b": ("aaab", "aabb"), "ej361c": ("aaab", "aabb"),
}
PASO_A_PASO_R = {"ej355": ("000", "1011"), "ej356": ("0010001", "01")}

IDEAS = {
    "ej345": ("Cada 0 apila una X; al llegar el primer 1 se pasa a q1, donde cada 1 desapila una X. La λ-transición a qf solo "
              "se puede tomar cuando en el tope queda la Z, es decir, cuando hay tantos 1 como 0. Con n = 0 (la cadena vacía) la "
              "transición λ sale directamente de q0."),
    "ej346": ("Es no determinista: antes de leer nada, una λ-transición elige qué igualdad se va a comprobar. Rama de arriba "
              "(i = j): q1 apila una X por cada a, q2 la desapila con cada b y, cuando queda la Z, q3 deja pasar cualquier número de c. "
              "Rama de abajo (j = k): q4 deja pasar las a sin tocar la pila, q5 apila una X por cada b y q6 la desapila con cada c. "
              "La cadena se acepta si alguna de las dos ramas la consume toda y llega a su estado final (q3 o q7)."),
    "ej347": ("La pila guarda v = #₀ − 2·#₁ como v símbolos A (sobran ceros) o −v símbolos B (faltan ceros). Un 0 suma 1: "
              "desapila una B si la hay y, si no, apila una A. Un 1 resta 2: se resta una unidad al leerlo (q0 → q1) y la otra con una "
              "transición λ de q1 a q0, que desapila una A o apila una B. Cuando solo queda la Z (v = 0) una λ-transición lleva a qf."),
    "ej348": ("Un solo estado (q0, también final). Cada 0 apila una X: la pila cuenta los ceros que sobran. Cada 1 desapila una X; si no "
              "hay ninguna (tope Z) no existe transición y el autómata se bloquea: ese prefijo tiene más unos que ceros. Como se acepta "
              "en q0 con cualquier contenido de la pila, λ y todas las cadenas que nunca se bloquean pertenecen al lenguaje."),
    "ej349": ("Se apila una X por cada a y por cada b y se desapila una por cada c; el estado recuerda en qué fase se está (q0: a, "
              "q1: b, q2: c). Si la Z queda al descubierto al terminar, hay exactamente n + m letras c. La λ-transición de q0 a qf "
              "cubre la cadena vacía (n = m = 0)."),
    "ej350": ("Se interpreta con |ω₁| = |ω₂| y Σ = {0, 1} (ver la sección de interpretaciones). q0 apila ω₁ símbolo a símbolo; una "
              "λ-transición adivina dónde termina ω₁. q1 compara ω₂ con la pila: como el tope es el último símbolo de ω₁, se compara "
              "con ω₂ leída de izquierda a derecha, o sea ω₁ con ω₂ᴿ. Mientras coinciden se queda en q1; en el primer desacuerdo pasa a "
              "q2, donde sigue desapilando un símbolo por cada símbolo leído (sin comparar) para que las longitudes sean iguales. "
              "Solo q2 llega a qf: si todo coincide, la cadena se rechaza."),
    "ej351": ("Se lee «ab» (q0 → q1 → q2). En q2, una a empieza un bloque «ab» del grupo (ab)ⁿ: se apila una X (q3) y la b regresa a q2. "
              "La primera b que llega a q2 sin a antes es la b suelta: pasa a q4. Por cada «ba» final, q4 lee la b desapilando una X "
              "y q5 lee la a. Se acepta cuando la pila vuelve a la Z (hay tantos «ba» como «ab»)."),
    "ej355": ("Es el diagrama de la Figura 1 de la Lista 5, tal cual: un solo estado A y acepta por pila vacía. α₀ se escribe Z, "
              "como en JFLAP."),
    "ej356": ("Es el diagrama de la Figura 2 de la Lista 5, tal cual: dos estados A y B y acepta por pila vacía. α₀ se escribe Z."),
    "ej357": ("Cada a del principio apila una X; las b se leen sin cambiar la pila (la b solo se puede leer con una X en el tope, lo que "
              "obliga a que haya al menos una a antes) y las a finales desapilan una X cada una. Cuando solo queda la Z, una "
              "λ-transición la desapila y la pila queda vacía. Con m ≥ 1 y n ≥ 1 se garantiza que hay b y a de cada tipo."),
    "ej358": ("Cada a apila dos X (con la Z: «XXZ»; con una X en el tope: «XXX») y cada b desapila una; al llegar a la Z una "
              "λ-transición la desapila. Se vacía la pila exactamente cuando hay 2n letras b."),
    "ej359": ("Cada a apila una X, cada b desapila una (así que m b) y, con la Z al descubierto, las c se leen sin tocar la pila "
              "(al menos una para llegar a q2). Una λ-transición final desapila la Z."),
    "ej360": ("El mismo autómata del ejercicio 357 con el criterio por estado final: en lugar de desapilar la Z, la λ-transición final "
              "la deja y pasa al estado final qf."),
    "ej361b": ("Se apila una X por cada a y se desapila una por cada b. Al terminar las b (o sin ninguna) hay que quitar al menos una X "
               "más: la λ-transición que desapila una X (de q0 o de q1) solo existe si queda una a sin pareja, o sea si n < m; "
               "después q2 vacía toda la pila (X y Z)."),
    "ej361c": ("Igual que 361(b), pero en lugar de vaciar la pila la λ-transición solo verifica que en el tope haya una X (queda una a sin "
               "pareja) y pasa al estado final q2, que no tiene transiciones de salida: solo acepta si ya se leyó toda la cadena."),
}

INTERPRETACIONES = """\
## Interpretaciones y convenciones

- **Notación de las transiciones.** `lee, retira / apila` como en la Lista 5 y como las captura JFLAP (en JFLAP se ve `lee, retira; apila`). `λ` en *lee* es no consumir entrada; en *retira*, no mirar ni quitar nada de la pila; en *apila*, no agregar nada. En *retira* y *apila* **la primera letra es la del tope**: `a, Z / XZ` quita la Z y vuelve a colocarla debajo de una X, es decir, solo apila una X (el Anexo 1 lo llama `push(X)`).
- **Símbolo inicial de la pila.** Es la `Z` de JFLAP (en la Lista 5, α₀). JFLAP siempre empieza con `Z`, por eso los `.jff` de esta práctica la usan.
- **Pila en las tablas.** Se escribe con el tope **a la derecha**, como en el Anexo 1 del enunciado: `ZXX` tiene la Z en el fondo y dos X encima. La pila vacía se escribe λ.
- **Criterio de aceptación.** Los ejercicios 345 a 351 piden aceptar *por estado de aceptación*; 357, 358, 359 y 361(b), *por pila vacía*; 360 y 361(c), *por estado final*; 355 y 356 dan autómatas que aceptan por pila vacía. La cadena se acepta si **se consume toda** y se cumple el criterio en **al menos un** recorrido.
- **ℕ = {0, 1, 2, …}.** Donde el enunciado dice «n ∈ ℕ» (345, 349, 351) la cadena vacía (o la que tiene n = 0) pertenece al lenguaje.
- **Ejercicio 350.** Se toma L = {ω₁ω₂ : |ω₁| = |ω₂| y ω₁ ≠ ω₂ᴿ} sobre Σ = {0, 1}: las cadenas de longitud par que **no** son palíndromos. Si no se exigiera |ω₁| = |ω₂|, toda cadena no vacía estaría en el lenguaje (basta ω₁ = λ y ω₂ = ω, porque ω ≠ λ), y el ejercicio se reduciría a un autómata de un estado; el enunciado de la Lista 5 no dice el alfabeto ni la condición de longitud, así que esta es la lectura que le da sentido al ejercicio.
- **Ejercicios 355 y 356.** Piden dibujar el diagrama de un autómata con pila de las figuras y las descripciones instantáneas de la palabra indicada. Se dibuja P tal cual está en la figura y, además, el autómata R equivalente que acepta **por estado final** (construcción estándar, `pila.pila_vacia_a_estado_final`): un estado inicial nuevo coloca un fondo nuevo (la Z de JFLAP) debajo del símbolo inicial de P; cuando P vacía su pila solo queda el fondo nuevo y R pasa a un estado final nuevo. Se comprobó que L(R) = N(P) con todas las cadenas de {0, 1}* de longitud ≤ 10 y con JFLAP.
"""


def leer_jflap():
    sim, gen = {}, {}
    for linea in SALIDA_JFLAP.read_text(encoding="utf-8").splitlines():
        p = linea.split("\t")
        if p[0] == "SIM":
            sim[(p[1], "" if p[2] == LAMBDA else p[2])] = p[3] == "acepta"
        elif p[0] == "GEN":
            gen.setdefault((p[1], "" if p[2] == LAMBDA else p[2]), {})[int(p[3])] = p[4].split(" ")
    return sim, gen


def _celda(texto):
    return str(texto).replace("|", r"\|")        # una barra vertical dentro de una celda rompería la tabla


def tabla(encabezados, filas):
    lineas = ["| " + " | ".join(encabezados) + " |", "|" + "|".join("---" for _ in encabezados) + "|"]
    for fila in filas:
        lineas.append("| " + " | ".join(_celda(c) for c in fila) + " |")
    return "\n".join(lineas)


def v(w):
    return w if w else LAMBDA


def si_no(x):
    return "sí" if x else "no"


def transiciones_md(a):
    filas = [(t.desde, v(t.lee), v(t.retira), t.hacia, v(t.apila), t.operacion()) for t in a.transiciones()]
    return tabla(["Desde", "Lee", "Retira", "Hacia", "Apila", "Operación"], filas)


def diseno_md(a):
    finales = ", ".join(sorted(a.finales)) if a.finales else "— (no se usan)"
    criterio = P.CRITERIOS[a.criterio].lower()
    filas = [("Estados Q", ", ".join(a.estados)), ("Estado inicial q₀", a.inicial), ("Alfabeto de entrada Σ", "{" + ", ".join(a.alfabeto) + "}"),
             ("Alfabeto de pila Γ", "{" + ", ".join(a.alfabeto_pila) + "}"), ("Símbolo inicial de la pila", a.fondo),
             ("Estados finales F", finales), ("Criterio de aceptación", criterio),
             ("Determinista", si_no(a.es_determinista()))]
    return tabla(["Componente", "Valor"], filas)


def tabla_de_cadenas(clave, a, cadenas, sim):
    filas = []
    for w, dentro in cadenas:
        filas.append((v(w), "pertenece" if dentro else "no pertenece", "acepta" if a.acepta(w) else "rechaza",
                      "acepta" if sim[(clave, w)] else "rechaza"))
    return tabla(["Cadena", "Según el lenguaje", "Simulador", "JFLAP"], filas)


def paso_a_paso_md(clave, a, w, gen):
    c = a.ejecutar(w)
    caminos = c.caminos()
    camino = caminos[0]
    veredicto = "ACEPTADA" if c.aceptada else "RECHAZADA"
    texto = [f"**`{v(w)}` → {veredicto}.** " + (
        f"Camino que acepta (de {len(caminos)} recorridos distintos):" if c.aceptada and len(caminos) > 1 else
        ("Único recorrido, que acepta:" if c.aceptada else
         (f"Ninguno de los {len(caminos)} recorridos acepta; se muestra el que más entrada consumió:" if len(caminos) > 1
          else "Único recorrido, que no acepta:")))]
    texto += ["", "```text", P.tabla_de_camino(camino), "```", ""]
    corto, motivo = c.veredicto()
    if c.aceptada:
        texto.append(f"Resultado: {motivo}.")
    else:
        final = camino.nodos[-1].configuracion
        if final.restante:
            razon = f"se bloquea en {final.estado} con «{final.restante}» sin leer"
        elif a.criterio == P.ESTADO_FINAL:
            razon = f"consume toda la cadena pero {final.estado} no es final"
        else:
            razon = f"consume toda la cadena pero la pila no queda vacía ({P.texto_de_pila(final.pila)})"
        texto.append(f"Resultado: este recorrido {razon}; {motivo}.")
    por_paso = gen.get((clave, w))
    if por_paso:
        lineas = [f"- paso {k}: " + "  ".join(por_paso[k]) for k in sorted(por_paso)]
        texto += ["", "<details><summary>Configuraciones por las que pasa JFLAP (Step by State), paso a paso</summary>", "",
                  "Cada paso es una transición. Entre paréntesis, (estado, entrada pendiente, pila) con el tope a la derecha; si hay varias, "
                  "JFLAP explora todas a la vez.", ""] + lineas + ["", "</details>"]
    return "\n".join(texto)


def seccion_de_ejercicio(clave, e, sim, gen, nombre_png):
    a = e.automata()
    partes = [f"### {e.titulo}", "", f"**Enunciado.** {e.enunciado}", "", f"**Lenguaje.** {e.lenguaje}.", ""]
    if e.nota:
        partes += [f"*Nota.* {e.nota}", ""]
    partes += ["#### Diseño", "", IDEAS[clave], "", diseno_md(a), "", "#### Transiciones", "", transiciones_md(a), ""]
    partes += ["#### Captura de JFLAP", "",
               f"![{a.nombre} dibujado por JFLAP](../../evidencias/practica6/jflap/{nombre_png}.png)", "",
               f"Archivo para JFLAP: [`pilas/{a.nombre}.jff`](../../pilas/{a.nombre}.jff) (se abre con *File → Open*; para probar cadenas, "
               f"*Input → Step by State…* o *Fast Run…* y elegir «{'Final State' if a.criterio == P.ESTADO_FINAL else 'Empty Stack'}»).", ""]
    if e.pertenece is not None:
        n = sum(1 for _ in e.todas())
        partes += ["#### Pruebas", "",
                   f"Se comparó el autómata con la definición del lenguaje en las {n:,} cadenas de Σ* de longitud ≤ {e.largo}: sin diferencias. "
                   "JFLAP dio el mismo veredicto en las cadenas del catálogo y en todas las de Σ* hasta la longitud 5 "
                   "(ver `evidencias/practica6/jflap_salida.txt`).", "", tabla_de_cadenas(clave, a, e.cadenas(), sim), ""]
    else:
        partes += ["#### Pruebas", "",
                   "Estas figuras no definen un lenguaje conocido por su cuenta; el simulador y JFLAP se compararon entre sí con todas las cadenas "
                   "de {0, 1}* hasta la longitud 5 (63 cadenas) con el mismo veredicto en todas (`evidencias/practica6/jflap_salida.txt`).", ""]
    ok, mal = PASO_A_PASO[clave]
    partes += ["#### Procesamiento paso a paso", "", paso_a_paso_md(clave, a, ok, gen), "", paso_a_paso_md(clave, a, mal, gen), ""]
    return "\n".join(partes)


def seccion_de_r(clave, sim, gen):
    p = L5.EJERCICIOS[clave].automata()
    r = P.pila_vacia_a_estado_final(p, nombre=f"Ej_{clave[2:]}_R_estado_final")
    ok, mal = PASO_A_PASO_R[clave]
    n = clave[2:]
    partes = [f"### Autómata R del ejercicio {n}: el mismo lenguaje por estado final", "",
              f"R se construye a partir del P de la Figura (ejercicio {n}) con `pila.pila_vacia_a_estado_final`: estado inicial nuevo `s`, estado final "
              "nuevo `f`, el símbolo inicial de P pasa a ser `W` y la `Z` queda como fondo nuevo. L(R) = N(P) (comprobado con todas las cadenas de "
              "{0, 1}* hasta la longitud 10 y con JFLAP).", "", diseno_md(r), "", "#### Transiciones", "", transiciones_md(r), "",
              f"![{r.nombre} dibujado por JFLAP](../../evidencias/practica6/jflap/{r.nombre}.png)", "",
              f"Archivo para JFLAP: [`pilas/{r.nombre}.jff`](../../pilas/{r.nombre}.jff).", "",
              "#### Procesamiento paso a paso", "", paso_a_paso_md(clave + "_R", r, ok, gen), "", paso_a_paso_md(clave + "_R", r, mal, gen), ""]
    return "\n".join(partes)


def seccion_361a():
    g = L5.gramatica_361a()
    probadas = [w for w in L5.cadenas_hasta("ab", 9)]
    iguales = all(g.acepta(w) == L5.p361(w) for w in probadas)
    pertenecen = sum(1 for w in probadas if L5.p361(w))
    return "\n".join([
        "### Ejercicio 361(a) de la Lista 5: gramática", "",
        "**Lenguaje.** L = {aᵐbⁿ : n < m}. Una cadena de L es aʲ · a · aᵏbᵏ con j, k ≥ 0 (hay al menos una a de más).", "",
        "```text", str(g), "```", "",
        "- `T → aTb | λ` genera aᵏbᵏ (k ≥ 0).", "- `S → aT` coloca una a de más delante de aᵏbᵏ y `S → aS` agrega las demás a.", "",
        f"Se comparó la gramática (con Earley, `gramaticas.py`) con la definición del lenguaje en las {len(probadas):,} cadenas de {{a, b}}* de longitud ≤ 9, "
        f"de las que {pertenecen} pertenecen: {'sin diferencias' if iguales else 'HAY DIFERENCIAS'}. Archivo para JFLAP: [`gramaticas/ej361a.jff`](../../gramaticas/ej361a.jff).", "",
        "Derivación de `aaabb` (m = 3, n = 2): S ⇒ aT ⇒ aaTb ⇒ aaaTbb ⇒ aaabb (con T → aTb dos veces y T → λ). "
        "Derivación de `aaaab` (m = 4, n = 1): S ⇒ aS ⇒ aaT ⇒ aaaTb ⇒ aaaab.", ""])


def resumen_md(sim):
    filas = []
    for clave, e in L5.EJERCICIOS.items():
        a = e.automata()
        casos = [(k, w) for (k, w) in sim if k == clave]
        filas.append((e.numero if not clave.startswith("ej361") else clave[2:], e.lenguaje, P.CRITERIOS[e.criterio].lower(), len(a.estados),
                      len(a.transiciones()), si_no(a.es_determinista()), f"[`{a.nombre}.jff`](../../pilas/{a.nombre}.jff)", len(casos)))
    return tabla(["Ej.", "Lenguaje", "Criterio", "Estados", "Transiciones", "Determinista", "Archivo", "Cadenas en JFLAP"], filas)


def construir_01(sim, gen):
    partes = ["# Ejercicio 1. Autómatas de pila en JFLAP (sección «Autómatas con Pila» de la Lista 5)", "",
              "Se diseñaron los autómatas de pila de los ejercicios **345 a 351** y **355 a 361** de la Lista 5 (los ejercicios 352 a 354 piden las "
              "descripciones instantáneas y están en [02-descripciones-instantaneas.md](02-descripciones-instantaneas.md)). Cada autómata está "
              "guardado en formato `.jff` en [`pilas/`](../../pilas/), se capturó en JFLAP y se probó con cadenas que pertenecen y que no pertenecen al lenguaje.", "",
              "## Cómo se comprobó cada autómata", "",
              "1. **Contra la definición del lenguaje.** `src/lista5_pila.py` define cada lenguaje con un predicado de Python que no usa autómatas "
              "(por ejemplo, `w == '0'*n + '1'*n`); el autómata y el predicado deben coincidir en **todas** las cadenas de Σ* hasta una longitud (511 a 3,280 cadenas por ejercicio).",
              "2. **Contra JFLAP 7.1.** `herramientas/jflap_practica6.js` carga cada `.jff` con las clases de JFLAP (`file.XMLCodec` y `automata.pda.PDAStepByStateSimulator`), "
              "elige el criterio de aceptación del ejercicio y prueba las cadenas: el veredicto de JFLAP coincidió con el esperado en las "
              f"{sum(1 for _ in sim):,} cadenas probadas, y las configuraciones por las que pasa JFLAP en cada paso (para las cadenas de `pilas/trazas.txt`) son **las mismas** que calcula el simulador "
              "(`tests/test_lista5_pila.py`).",
              "3. **Con pytest** en las tres versiones de Python (`tests/test_pila.py`, `tests/test_lista5_pila.py`, `tests/test_formatos_pila.py`).", "",
              "Las imágenes de los autómatas las dibuja el propio panel de JFLAP (`gui.viewer.AutomatonPane`) sobre una imagen: `herramientas/jflap_capturas_practica6.js`.", "",
              INTERPRETACIONES, "## Resumen", "", resumen_md(sim), "", "## Ejercicios", ""]
    for clave, e in L5.EJERCICIOS.items():
        if clave == "ej361b":
            partes += [seccion_361a(), ""]
        partes += [seccion_de_ejercicio(clave, e, sim, gen, L5.EJERCICIOS[clave].automata().nombre), ""]
        if clave in ("ej355", "ej356"):
            partes += [seccion_de_r(clave, sim, gen), ""]
    return "\n".join(partes).rstrip() + "\n"


def construir_02(gen):
    partes = ["# Descripciones instantáneas (ejercicios 352 a 356 de la Lista 5)", "",
              "Una **descripción instantánea** (configuración) es la terna (estado, entrada pendiente, contenido de la pila). `⊢` es «pasa en un paso a». "
              "La pila se escribe con el tope a la derecha (como el Anexo 1 del enunciado) y λ es la entrada o la pila vacía. Todas las cadenas se simularon también en JFLAP "
              "con el mismo resultado.", ""]
    for numero, (clave, w) in L5.DESCRIPCIONES.items():
        e = L5.EJERCICIOS[clave]
        a = e.automata()
        c = a.ejecutar(w)
        caminos = c.caminos()
        partes += [f"## Ejercicio {numero}", "",
                   {352: "Descripciones instantáneas del autómata del ejercicio 345 con ω = 00111.",
                    353: "Descripciones instantáneas del autómata del ejercicio 346 con ω = aabbcc.",
                    354: "Descripciones instantáneas del autómata del ejercicio 346 con ω = aaabbc.",
                    355: "Diagrama del autómata P (Figura 1) y descripciones instantáneas con ω = 1011.",
                    356: "Diagrama del autómata P (Figura 2) y descripciones instantáneas con ω = 0010001."}[numero], ""]
        if numero in (355, 356):
            partes += [f"![{a.nombre} dibujado por JFLAP](../../evidencias/practica6/jflap/{a.nombre}.png)", "",
                       f"Detalle de las transiciones y del autómata R por estado final en [01-automatas-de-pila-jflap.md](01-automatas-de-pila-jflap.md).", ""]
        veredicto = "se acepta" if c.aceptada else "se rechaza"
        partes += [f"**Resultado:** ω = `{w}` **{veredicto}** (criterio: {P.CRITERIOS[a.criterio].lower()}). "
                   f"El autómata tiene {len(caminos)} recorrido{'s' if len(caminos) != 1 else ''} distinto{'s' if len(caminos) != 1 else ''}"
                   + (f"; {sum(1 for x in caminos if x.aceptado)} {'acepta' if sum(1 for x in caminos if x.aceptado) == 1 else 'aceptan'}." if c.aceptada else "; ninguno acepta.")
                   + "", ""]
        for i, cam in enumerate(caminos, start=1):
            etiqueta = "ACEPTA" if cam.aceptado else "no acepta"
            partes += [f"**Recorrido {i}: {etiqueta}**", "", "```text", P.descripciones_instantaneas(cam), "```", ""]
        # una tabla del recorrido que se muestra primero
        partes += ["Recorrido " + ("que acepta" if c.aceptada else "que más entrada consume") + " (el primero de la lista), con la operación de cada paso:", "", "```text",
                   P.tabla_de_camino(caminos[0]), "```", ""]
    return "\n".join(partes).rstrip() + "\n"


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    sim, gen = leer_jflap()
    (DESTINO / "01-automatas-de-pila-jflap.md").write_text(construir_01(sim, gen), encoding="utf-8", newline="\n")
    (DESTINO / "02-descripciones-instantaneas.md").write_text(construir_02(gen), encoding="utf-8", newline="\n")
    print("Escritos:", *sorted(p.name for p in DESTINO.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
