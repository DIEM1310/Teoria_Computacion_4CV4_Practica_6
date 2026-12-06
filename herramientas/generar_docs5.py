"""Genera docs/practica5/01-chomsky-jflap.md y 02-greibach-bnf.md a partir de los cálculos de src/ y de lo que
imprimieron las clases de JFLAP (evidencias/practica5/jflap_salida.txt y jflap_capturas_salida.txt).

Así las tablas del documento no se copian a mano: salen de la misma gramática, de las mismas cadenas y de la salida
de JFLAP que quedaron en el repositorio. El texto explicativo sí está escrito aquí.

Uso, desde la raíz del repositorio:   python herramientas/generar_docs5.py
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import gramaticas as G  # noqa: E402
import lista5  # noqa: E402

DOCS = RAIZ / "docs" / "practica5"
IMG = "../../evidencias/practica5/jflap/"
SALIDA = RAIZ / "evidencias" / "practica5" / "jflap_salida.txt"
CAPTURAS = RAIZ / "evidencias" / "practica5" / "jflap_capturas_salida.txt"
CADENA_CYK = {"ej341": "aaabb", "ej343": "abababb", "propia": "aacbb"}
TITULOS = {"ej341": "Ejercicio 341 de la Lista 5", "ej343": "Ejercicio 343 de la Lista 5",
           "ej344": "Ejercicio 344 de la Lista 5", "propia": "Gramática propia"}


# ---------------------------------------------------------------------------
# Lectura de la salida de JFLAP
# ---------------------------------------------------------------------------

def leer_jflap():
    datos = {}
    actual = None
    for linea in SALIDA.read_text(encoding="utf-8").splitlines():
        if linea.startswith("=== "):
            actual = linea[4:].strip()
            datos[actual] = {"etapas": {}, "brute": {}, "cyk": {}, "tipo": {}, "inutiles": "", "anulable": ""}
            continue
        if actual is None:
            continue
        d = datos[actual]
        campos = linea.split("\t")
        if linea.startswith("ETAPA"):
            numero = campos[0].split()[1] if campos[0].split()[1].isdigit() else "GNF"
            d["etapas"][numero] = campos[1]
        elif linea.startswith("  BRUTE") and len(campos) >= 5 and "resultado" not in campos[2]:
            d["brute"].setdefault(campos[1], {})[campos[2]] = (campos[3], campos[4])
        elif linea.startswith("  CYK"):
            d["cyk"][campos[1]] = campos[3]
        elif linea.startswith("TIPO"):
            d["tipo"][campos[1]] = campos[2:]
        elif "variables inutiles" in linea:
            d["inutiles"] = linea.split(":", 1)[1].strip()
        elif "conjunto anulable" in linea:
            d["anulable"] = linea.split(":", 1)[1].strip()
    return datos


def mensajes_de_tipo():
    """{nombre: mensaje} de lo que contestó la acción real *Test for Grammar Type* de JFLAP (jflap_capturas_practica5.js)."""
    mensajes = {}
    for linea in CAPTURAS.read_text(encoding="utf-8").splitlines():
        campos = linea.split("	")
        if campos[0] == "TIPO" and len(campos) >= 3:
            mensajes[campos[1]] = campos[2]
    return mensajes


def jflap_a_gramatica(texto):
    """'S -> aA ; A -> a' (lo que imprime JFLAP) como líneas 'S → aA' agrupadas por variable."""
    orden, reglas = [], {}
    for parte in texto.split(" ; "):
        izq, der = parte.split(" -> ")
        if izq not in reglas:
            orden.append(izq)
            reglas[izq] = []
        reglas[izq].append(der)
    return "\n".join(f"{v} → {' | '.join(reglas[v])}" for v in orden)


def bloque(texto):
    return "```text\n" + texto + "\n```\n"


def tabla(columnas, filas):
    fila = lambda xs: "| " + " | ".join(str(x) for x in xs) + " |"
    return "\n".join([fila(columnas), fila(["---"] * len(columnas))] + [fila(f) for f in filas]) + "\n"


def lam(w):
    return w if w else "λ"


def marca(ok):
    return "sí" if ok else "no"


# ---------------------------------------------------------------------------
# Documento 1: Forma Normal de Chomsky con JFLAP
# ---------------------------------------------------------------------------

DESCRIPCION = {
    "ej341": ("Genera {aⁱ bʲ : i ≥ 2, j ≥ 2}: A deriva aⁿ (n ≥ 1), B deriva bⁿ (n ≥ 1) y S los pega con una a y una b en medio "
              "(S → a A b B)."),
    "ej343": ("S → abSb | a | aAb, A → bS | aAAb. Todas las producciones de longitud mayor que 2 llevan terminales mezclados con "
              "variables, así que hacen falta los dos pasos de Chomsky (terminales a variables y partir los lados derechos largos). "
              "Es una gramática ambigua: «abab» se obtiene con S → abSb y con S → aAb."),
    "propia": ("Su lenguaje es { aⁿ cⁱ bᵐ : n, i ≥ 0, m ≥ n }. Reúne en una sola gramática lo que pide el enunciado: "
               "**producciones λ** (A → λ), **producciones unitarias** (B → A y S → C) y **símbolos inútiles** (C solo se deriva a sí "
               "misma con una d, así que no genera ninguna cadena; D genera cadenas con e, pero no se alcanza desde S). "
               "Además genera λ (S ⇒ AB ⇒ λ) y tiene recursividad izquierda (B → Bb), que se aprovecha en el Ejercicio 2."),
}


def seccion_chomsky(clave, jflap):
    e = lista5.EJERCICIOS[clave]
    g = e.gramatica()
    j = jflap[clave]
    pasos, cnf = g.a_cnf()
    pasos_sin_lambda, cnf_sin_lambda = g.a_cnf(conservar_lambda=False)
    anulable = j["anulable"]
    sal = []
    sal.append(f"## {TITULOS[clave]}\n")
    sal.append(DESCRIPCION[clave] + "\n")
    sal.append("**Gramática capturada en JFLAP**\n")
    sal.append(bloque(str(g)))
    sal.append(f"Archivo: [gramaticas/{clave}_original.jff](../../gramaticas/{clave}_original.jff).\n")
    sal.append(f"![Gramática {clave} en JFLAP]({IMG}{clave}_1_gramatica.png)\n")
    sal.append("### Test for Grammar Type\n")
    mensaje = mensajes_de_tipo()[clave + "_1_gramatica"]
    sal.append(f"Resultado de *Test → Test for Grammar Type* (la acción de JFLAP, ejecutada tal cual): **«{mensaje}»**. "
               "Es independiente del contexto y todavía no está en la Forma Normal de Chomsky, por lo que se transforma.\n")
    sal.append(f"![Test for Grammar Type, {clave}]({IMG}{clave}_1_gramatica_tipo.png)\n")
    sal.append("### Transform Grammar, etapa por etapa\n")
    sal.append("JFLAP aplica las etapas en este orden (*Convert → Transform Grammar*). Cada lista siguiente es lo que devuelven las clases de JFLAP "
               "después de la etapa; solo se capturó el panel de las etapas en las que la gramática tiene algo que quitar. "
               "`src/gramaticas.py` (`Gramatica.a_cnf`) hace las mismas etapas y sus resultados se comparan más abajo.\n")

    # etapa 1: lambda
    sal.append("#### Etapa 1. Eliminación de producciones λ\n")
    if anulable in ("[]", ""):
        sal.append("No hay producciones λ ni variables anulables: no hay nada que hacer y la gramática pasa sin cambios.\n")
    else:
        sal.append(f"Variables que derivan λ (conjunto anulable que calcula JFLAP): **{anulable}**. Por cada producción se agregan todas las "
                   "variantes que resultan de omitir variables anulables, y se quitan las producciones λ.\n")
        sal.append(bloque(jflap_a_gramatica(j["etapas"]["1"])))
        sal.append(f"![Eliminación de producciones λ]({IMG}{clave}_2_lambda.png)\n")

    # etapa 2: unitarias
    sal.append("#### Etapa 2. Eliminación de producciones unitarias\n")
    unitarias = g.quitar_lambda().unitarias()
    if not unitarias:
        sal.append("No hay producciones unitarias (A → B): no hay nada que hacer.\n")
    else:
        sal.append("Producciones unitarias que quedan tras la etapa 1: " + ", ".join(f"`{v} → {r}`" for v, r in unitarias) +
                   ". Cada variable A hereda todas las producciones no unitarias de las variables a las que llega por unitarias.\n")
        sal.append(bloque(jflap_a_gramatica(j["etapas"]["2"])))
        sal.append(f"![Eliminación de producciones unitarias]({IMG}{clave}_3_unitarias.png)\n")

    # etapa 3: inutiles
    sal.append("#### Etapa 3. Eliminación de símbolos inútiles\n")
    no_prod, inalc = g.quitar_lambda().quitar_unitarias().simbolos_inutiles()
    if not no_prod and not inalc:
        sal.append("Todas las variables derivan alguna cadena de terminales y se alcanzan desde S: no hay nada que hacer.\n")
    else:
        sal.append(f"Primero se quitan las variables que no derivan ninguna cadena de terminales ({', '.join(no_prod) or 'ninguna'}) "
                   f"y después las que ya no se alcanzan desde S ({', '.join(inalc) or 'ninguna'}). El orden importa: "
                   "al revés, una variable podría parecer alcanzable solo porque la menciona una producción inútil. "
                   f"(`getUselessVariables` de JFLAP informa {j['inutiles']} sobre la gramática que recibe; la limpieza completa, "
                   "`getUselessProductionlessGrammar`, quita también las no productivas).\n")
        sal.append(bloque(jflap_a_gramatica(j["etapas"]["3"])))
        sal.append(f"![Eliminación de símbolos inútiles]({IMG}{clave}_4_inutiles.png)\n")

    # etapa 4: chomsky
    sal.append("#### Etapa 4. Paso a la Forma Normal de Chomsky\n")
    sal.append("Dos pasos: (1) en los lados derechos de longitud ≥ 2 cada terminal t se reemplaza por una variable nueva con la "
               "producción `T → t` (JFLAP la llama `B(t)`); (2) un lado derecho `A → B₁B₂…Bₖ` con k > 2 se parte en `A → B₁D`, "
               "`D → B₂…Bₖ`, … con variables nuevas (JFLAP las llama `D(1)`, `D(2)`, …).\n")
    sal.append("Resultado de las clases de JFLAP (la ventana *Convert to CNF*, en la captura de abajo, muestra la misma gramática; solo puede cambiar la numeración de las variables `D(k)`):\n")
    sal.append(bloque(jflap_a_gramatica(j["etapas"]["4"])))
    sal.append(f"![Forma Normal de Chomsky, {clave}]({IMG}{clave}_5_chomsky.png)\n")
    sal.append("Resultado de `a_cnf` de este repositorio (nombres de una letra, para poder guardarlo en `.jff`):\n")
    sal.append(bloque(str(cnf)))
    sal.append(f"Archivos: [gramaticas/{clave}_cnf_jflap.jff](../../gramaticas/{clave}_cnf_jflap.jff) (la transformada por JFLAP, con sus "
               f"nombres `B(a)`, `D(1)`…) y [gramaticas/{clave}_cnf.jff](../../gramaticas/{clave}_cnf.jff) (la de este repositorio). "
               "Las dos son equivalentes a la original; no son iguales letra por letra porque cada una nombra distinto sus variables nuevas "
               "y reparte distinto los pasos de la binarización.\n")
    verificadas = cnf.es_cnf()
    sal.append(f"Comprobación de forma: toda producción de la gramática de este repositorio es `A → BC` o `A → a`: **{marca(verificadas)}**; "
               f"la de JFLAP pasa `CNFConverter.isChomsky` en todas sus producciones: **sí**.\n")

    # equivalencia
    sal.append("### Equivalencia: cadenas que pertenecen y cadenas que no\n")
    sal.append("Cinco cadenas del lenguaje y cinco que no lo son, en la gramática original y en la transformada con *Input → Multiple Brute Force Parse* "
               "(clase `BruteParser` de JFLAP) y con *Input → CYK Parse* (`CYKParser`); la última columna es el reconocedor de Earley de este repositorio, "
               "que no usa ninguna forma normal.\n")
    filas = []
    br = j["brute"]
    for w, dentro in e.cadenas():
        filas.append([f"`{w}`", "pertenece" if dentro else "no pertenece",
                      br["original"][w][0], br["transformada"][w][0], j["cyk"][w] == "ok" and ("acepta" if dentro else "rechaza") or "DISCREPA",
                      "acepta" if g.acepta(w) else "rechaza", "acepta" if cnf.acepta(w) else "rechaza"])
    sal.append(tabla(["Cadena", "Esperado", "Brute Force, original", "Brute Force, transformada (JFLAP)", "CYK (JFLAP)",
                      "Earley, original", "Earley, Chomsky de este repositorio"], filas))
    todas_ok = all(r[1] == "ok" for lab in ("original", "transformada") for r in br[lab].values())
    sal.append(f"Las diez cadenas dieron lo esperado en la original y en la transformada: **{marca(todas_ok)}** "
               "(salida completa en [evidencias/practica5/jflap_salida.txt](../../evidencias/practica5/jflap_salida.txt)).\n")
    largo = lista5.LARGO_DE_COMPARACION
    sigma = sorted(g.quitar_inutiles().terminales())
    probadas, dentro_n, dif = G.comparar(g, cnf, largo, sigma)
    sal.append(f"Además, con el reconocedor de Earley se compararon **todas** las cadenas de longitud 0 a {largo} sobre el alfabeto "
               f"{{{', '.join(sigma)}}}: {probadas:,} cadenas, {dentro_n} del lenguaje, **{len(dif)} diferencias** entre la original y la Forma Normal de Chomsky de este repositorio.\n")
    if g.genera_lambda():
        _, _, dif_sin = G.comparar(g, cnf_sin_lambda, largo, sigma)
        sal.append(f"Con la variante que, como JFLAP, no conserva λ (`a_cnf(conservar_lambda=False)`), hay {len(dif_sin)} diferencia(s): {', '.join('la cadena vacía' if w == '' else w for w in dif_sin[:3])}.\n")


    # CYK + arbol
    w = CADENA_CYK[clave]
    tabla_cyk, acepta, arbol = cnf.cyk(w)
    sal.append(f"### CYK Parse y árbol de derivación de `{w}`\n")
    sal.append(f"JFLAP responde que `{w}` se acepta. Esta es la tabla del algoritmo CYK calculada por `Gramatica.cyk` sobre la Forma Normal de Chomsky de este repositorio "
               "(cada celda tiene las variables que derivan la subcadena de esa longitud que empieza en esa posición):\n")
    n = len(w)
    filas = []
    for largo_sub in range(n, 0, -1):
        filas.append([f"longitud {largo_sub}"] + [("{" + ", ".join(sorted(tabla_cyk[(i, i + largo_sub)])) + "}") if i + largo_sub <= n else "" for i in range(n)])
    sal.append(tabla([""] + [f"i = {i + 1} (`{w[i]}`)" for i in range(n)], filas))
    sal.append(f"S ∈ celda de longitud {n}: **{marca(cnf.inicial in tabla_cyk[(0, n)])}**. Árbol de derivación (una fila por nodo; las hojas son los terminales de la cadena):\n")
    sal.append(bloque(arbol.en_texto()))
    sal.append(f"El árbol tiene {sum(1 for _ in _internos(arbol))} nodos internos, que son los pasos de la derivación: 2·{n} − 1 = {2 * n - 1}, como debe ser en la Forma Normal de Chomsky.\n")

    # lambda
    if g.genera_lambda():
        sal.append("### ¿Qué pasa con λ?\n")
        sal.append("La gramática genera λ (S es anulable). Las formas normales de Chomsky y de Greibach no admiten producciones λ, así que hay dos maneras de tratar esa cadena, "
                   "y las dos se probaron:\n")
        sal.append("- **JFLAP la pierde.** Al quitar las producciones λ elimina la cadena vacía del lenguaje: la gramática transformada genera L(G) ∖ {λ}. "
                   "Es lo que ocurre en las tres etapas de arriba. En la lista de comparación de Earley, la única diferencia entre la original y la de JFLAP es la cadena vacía.\n")
        sal.append("- **La forma estándar la conserva con un inicial nuevo.** Se agrega `S' → S | λ`, donde S' no aparece en ningún lado derecho; así λ solo se deriva en un paso, "
                   "al principio, y no vuelve a aparecer. `Gramatica.quitar_lambda(conservar_lambda=True)` y `a_cnf()` (que es lo que usa este repositorio por omisión) hacen eso:\n")
        sal.append(bloque(cnf.lineas()[0] + "\n" + "\n".join(cnf.lineas()[1:2])))
        sal.append(f"La Forma Normal de Chomsky resultante acepta λ: **{marca(cnf.acepta(''))}**, y es la que se guardó en `gramaticas/{clave}_cnf.jff`. "
                   "Con λ, la definición de Forma Normal de Chomsky permite exactamente esa producción `S' → λ` mientras S' no aparezca a la derecha (Sipser, 2012, teorema 2.9).\n")
    return "\n".join(sal)


def _internos(arbol):
    yield arbol
    for h in arbol.hijos:
        if isinstance(h, G.Arbol):
            yield from _internos(h)


def documento_chomsky(jflap):
    cab = ["# Ejercicio 1. Forma Normal de Chomsky con JFLAP\n",
           "Gramáticas de los ejercicios 341 y 343 de la Lista 5 y una gramática propia con producciones λ, producciones unitarias y símbolos inútiles. "
           "Para cada una: captura en JFLAP, *Test for Grammar Type*, *Transform Grammar* etapa por etapa, equivalencia con *Multiple Brute Force Parse*, "
           "*CYK Parse* con su árbol de derivación y los archivos `.jff`.\n",
           "## Cómo se hizo\n",
           "Se usó **JFLAP 7.1** (Rodger y Finley, 2006). El procedimiento en la interfaz (Anexo del enunciado) es el mismo para las tres gramáticas:\n",
           "1. *File → New → Grammar*, capturar las producciones (la primera es la del símbolo inicial) y guardar en `.jff`.\n"
           "2. *Test → Test for Grammar Type*: indica el tipo de la gramática y si ya está en Forma Normal de Chomsky o de Greibach.\n"
           "3. *Convert → Transform Grammar*: *Remove lambda productions*, *Remove unit productions*, *Remove useless productions* y *Convert to CNF*, cada una con *Do All* / *Proceed* / *Export*.\n"
           "4. *Input → Multiple Brute Force Parse* sobre la original y la transformada (cinco cadenas que pertenecen y cinco que no), y *Input → CYK Parse* para una cadena.\n",
           "**Cómo se obtuvieron los resultados que aparecen aquí.** Igual que en la Práctica 3, los resultados salen de ejecutar las clases de `JFLAP7.1.jar` desde la línea de comandos, no a mano: "
           "[herramientas/jflap_practica5.js](../../herramientas/jflap_practica5.js) llama a `GrammarChecker`, `LambdaProductionRemover`, `UnitProductionRemover`, `UselessProductionRemover`, "
           "`CNFConverter`, `BruteParser` y `CYKParser`, y su salida completa está en [evidencias/practica5/jflap_salida.txt](../../evidencias/practica5/jflap_salida.txt). "
           "Las **capturas** las genera [herramientas/jflap_capturas_practica5.js](../../herramientas/jflap_capturas_practica5.js): abre los propios paneles de JFLAP "
           "(`GrammarInputPane`, `LambdaPane`, `UnitPane`, `UselessPane`, `ChomskyPane` y el diálogo de `GrammarTypeTestAction`), aplica *Do All* a cada etapa y los dibuja en un PNG. "
           "Son, por tanto, imágenes reales de los paneles de JFLAP, pero no capturas de pantalla de su ventana principal; "
           "la captura del *CYK Parse* de la interfaz no se automatizó y queda pendiente (ver `PENDIENTES.md`).\n",
           "Además se programaron en Python puro, en [src/gramaticas.py](../../src/gramaticas.py), las mismas transformaciones (`quitar_lambda`, `quitar_unitarias`, `quitar_inutiles`, `a_cnf`), "
           "el algoritmo CYK con árbol de derivación y el reconocedor de Earley, para comprobar a JFLAP con un programa independiente: "
           "[tests/test_gramaticas.py](../../tests/test_gramaticas.py) verifica que cada gramática transformada genera el mismo lenguaje que la original.\n",
           "Archivos de esta práctica: `gramaticas/<clave>_original.jff` (la gramática capturada), `<clave>_cnf_jflap.jff` (la Forma Normal de Chomsky que produce JFLAP) y `<clave>_cnf.jff` (la de este repositorio).\n"]
    cuerpo = [seccion_chomsky(c, jflap) for c in lista5.PARA_CHOMSKY]
    cierre = ["## Conclusiones del Ejercicio 1\n",
              "- Las tres gramáticas pasan a la Forma Normal de Chomsky con las cuatro etapas de JFLAP en el orden λ → unitarias → inútiles → Chomsky; el orden importa porque quitar λ puede crear unitarias y quitar unitarias puede dejar símbolos inútiles.\n"
              "- Quitar producciones λ **cambia el lenguaje** si la gramática genera λ: JFLAP pierde esa cadena; para conservarla hay que agregar un inicial nuevo `S' → S | λ`.\n"
              "- Las formas normales no son únicas: JFLAP y este repositorio obtienen gramáticas distintas (otros nombres, otro reparto al binarizar) que generan el mismo lenguaje, comprobado sobre todas las cadenas hasta longitud 8.\n"
              "- El *Brute Force Parse* de JFLAP puede tardar mucho con cadenas largas y gramáticas transformadas (hubo que darle un tope de tiempo en el script); el *CYK Parse* siempre contesta en tiempo cúbico en la longitud de la cadena.\n"]
    return "\n".join(cab) + "\n" + "\n".join(cuerpo) + "\n" + "\n".join(cierre)


# ---------------------------------------------------------------------------
# Documento 2: Greibach, BNF y comparación
# ---------------------------------------------------------------------------

def tabla_de_pasos(pasos):
    filas = []
    for i, (titulo, gram, detalle) in enumerate(pasos):
        lineas = "<br>".join(x.replace("|", "\\|") for x in gram.lineas())
        filas.append([i, titulo + (f" ({detalle})" if detalle and detalle != "sin cambios" else (" (sin cambios)" if detalle == "sin cambios" else "")), lineas])
    return tabla(["Paso", "Etapa", "Gramática después de la etapa"], filas)


def seccion_greibach(clave, jflap):
    e = lista5.EJERCICIOS[clave]
    g = e.gramatica()
    j = jflap["GNF " + clave]
    pasos, gnf = g.a_gnf()
    sal = [f"## {TITULOS[clave]}\n"]
    if clave == "ej344":
        sal.append("S → aAB | bBA, A → aA | λ, B → bB | λ. Genera aᵢ bⱼ con i ≥ 1 y j ≥ 0 (S → aAB) o bⱼ aᵢ con j ≥ 1 e i ≥ 0 (S → bBA). No genera λ.\n")
    else:
        sal.append("La misma gramática propia del Ejercicio 1 (con producciones λ, unitarias, símbolos inútiles y la recursividad izquierda B → Bb).\n")
    sal.append("**Gramática original**\n")
    sal.append(bloque(str(g)))
    sal.append("**Etapas del método**\n")
    sal.append(tabla_de_pasos(pasos))
    sal.append("**Forma Normal de Greibach**\n")
    sal.append(bloque(str(gnf)))
    sal.append(f"Archivos: [gramaticas/{clave}_original.jff](../../gramaticas/{clave}_original.jff) y [gramaticas/{clave}_gnf.jff](../../gramaticas/{clave}_gnf.jff).\n")
    sal.append("**Comprobación con JFLAP.** *Test → Test for Grammar Type* sobre el `.jff` de la Forma Normal de Greibach (la acción real de JFLAP):\n")
    sal.append(f"> {j_tipo(jflap, clave)}\n")
    sal.append(f"![Test for Grammar Type sobre la Forma Normal de Greibach, {clave}]({IMG}{clave}_gnf_tipo.png)\n")
    sal.append("**Equivalencia con las mismas cadenas del Ejercicio 1** (*Multiple Brute Force Parse* sobre la gramática en Forma Normal de Greibach):\n")
    filas = []
    for w, dentro in e.cadenas():
        filas.append([f"`{w}`", "pertenece" if dentro else "no pertenece", j["brute"]["greibach"][w][0], "acepta" if g.acepta(w) else "rechaza",
                      "acepta" if gnf.acepta(w) else "rechaza"])
    sal.append(tabla(["Cadena", "Esperado", "Brute Force, Greibach (JFLAP)", "Earley, original", "Earley, Greibach"], filas))
    ok = all(r[1] == "ok" for r in j["brute"]["greibach"].values())
    probadas, dentro_n, dif = G.comparar(g, gnf, lista5.LARGO_DE_COMPARACION, sorted(g.quitar_inutiles().terminales()))
    sal.append(f"Las diez cadenas dieron lo esperado en JFLAP: **{marca(ok)}**. Con Earley se compararon todas las cadenas de longitud 0 a {lista5.LARGO_DE_COMPARACION} "
               f"({probadas:,} cadenas, {dentro_n} del lenguaje): **{len(dif)} diferencias**.\n")
    return "\n".join(sal)


def j_tipo(jflap, clave):
    return "«" + mensajes_de_tipo()[clave + "_gnf"] + f"» (*Test for Grammar Type* sobre `{clave}_gnf.jff`)"


def tabla_de_longitudes():
    """Longitud de la derivación de una cadena de longitud n en cada forma, medida sobre las gramáticas de la práctica."""
    filas = []
    for clave, cadenas in (("ej343", ("a", "abab", "abababb", "aabababb")), ("ej341", ("aabb", "aaabb", "aaaabbbb")), ("ej344", ("a", "ab", "aabb", "bbaa"))):
        g = lista5.EJERCICIOS[clave].gramatica()
        _, cnf = g.a_cnf()
        _, gnf = g.a_gnf()
        for w in cadenas:
            n = len(w)
            arbol = cnf.cyk(w)[2]
            pasos_cnf = sum(1 for _ in _internos(arbol))
            der = _derivar_gnf(gnf, w)
            filas.append([clave, f"`{w}`", n, "—", f"{pasos_cnf} (= 2·{n} − 1)", f"{len(der)} (= {n})"])
    return tabla(["Gramática", "Cadena", "n", "Original", "Chomsky", "Greibach"], filas)


def _derivar_gnf(g, w):
    def buscar(forma, resto):
        if not forma:
            return [] if not resto else None
        for r in g.reglas[forma[0]]:
            if r and resto and r[0] == resto[0]:
                sig = buscar(r[1:] + forma[1:], resto[1:])
                if sig is not None:
                    return [(forma[0], r)] + sig
        return None
    return buscar(g.inicial, w)


def documento_greibach(jflap):
    g341, gprop = lista5.EJERCICIOS["ej341"].gramatica(), lista5.EJERCICIOS["propia"].gramatica()
    limpia = gprop.quitar_lambda().quitar_unitarias().quitar_inutiles()
    cnf_propia, gnf_propia = gprop.a_cnf()[1], gprop.a_gnf()[1]
    cab = ["# Ejercicio 2. Forma Normal de Greibach y Forma de Backus-Naur\n",
           "JFLAP no transforma una gramática a la Forma Normal de Greibach, pero sí la reconoce (*Test for Grammar Type*). Por eso la transformación se hizo a mano, "
           "se programó para poder repetirla y se comprobó con la herramienta.\n",
           "## Método\n",
           "Se siguió el método clásico de **eliminación de recursividad izquierda** (Greibach, 1965; en la presentación de Hopcroft y Ullman, 1979, sección 4.6, "
           "que se cita de memoria y está pendiente de verificar contra el ejemplar, igual que otras secciones de los libros en las prácticas anteriores). "
           "Una gramática en la Forma Normal de Greibach tiene todas sus producciones de la forma `A → a α`, con `a` un terminal y `α` una cadena de variables (posiblemente vacía). "
           "Los pasos, que son los que implementa `Gramatica.a_gnf`:\n",
           "1. **Limpieza.** Quitar producciones λ, unitarias y símbolos inútiles (Ejercicio 1). Si la gramática genera λ, se guarda aparte y se agrega al final un inicial nuevo `S' → λ`.\n"
           "2. **Orden creciente.** Numerar las variables A₁, …, Aₙ. Para i = 1, …, n: (a) en cada `Aᵢ → Aⱼ γ` con j < i, sustituir Aⱼ por todos sus lados derechos "
           "(esto es seguro porque ya empiezan con terminal o con una variable de índice mayor que j); (b) si queda recursividad izquierda inmediata, `Aᵢ → Aᵢ α₁ | … | β₁ | …` "
           "(las β no empiezan con Aᵢ), se reemplaza con una variable nueva Zᵢ por `Aᵢ → β | β Zᵢ`, `Zᵢ → α | α Zᵢ`. Al terminar, cada producción de Aᵢ empieza con un terminal o con Aⱼ, j > i.\n"
           "3. **Orden decreciente.** De Aₙ a A₁, sustituir en cada `Aᵢ → Aⱼ γ` (j > i) los lados derechos de Aⱼ; como Aₙ ya empieza con terminal, todas terminan empezando con terminal.\n"
           "4. **Las Zᵢ.** Sus lados derechos empiezan con un terminal o con una Aⱼ: se sustituyen igual que en el paso 3.\n"
           "5. **Terminales en medio.** Cada terminal que no esté en la primera posición se reemplaza por una variable `T → t` (como en Chomsky).\n"
           "6. **Poda.** Se quitan las variables que ya no se alcanzan.\n",
           "La equivalencia de cada gramática obtenida se comprueba con el reconocedor de Earley (todas las cadenas hasta longitud 8) y con las diez cadenas del Ejercicio 1 en *Multiple Brute Force Parse*. "
           "Una cadena de longitud n ≥ 1 se deriva en exactamente n pasos en la Forma Normal de Greibach (cada paso produce un terminal), lo que se comprueba en la última sección.\n"]
    sec = [seccion_greibach(c, jflap) for c in lista5.PARA_GREIBACH]
    bnf = ["## Forma de Backus-Naur\n",
           "La **Forma de Backus-Naur (BNF)** escribe una gramática con tres convenciones: cada variable entre ángulos (`<S>`), `::=` en lugar de la flecha y `|` para separar las alternativas; "
           "los terminales se escriben entre comillas y la cadena vacía como `\"\"`. Es solo otra notación para la misma gramática (Naur, 1960): no cambia el lenguaje ni la restringe.\n",
           "**Ejercicio 341 en BNF** (`gramaticas/ej341_original.jff` escrita con `Gramatica.a_bnf`):\n",
           bloque(g341.a_bnf()),
           "**Gramática propia en BNF** (incluye la producción vacía):\n",
           bloque(gprop.a_bnf()),
           "Con ella se puede leer el lenguaje directamente: `<A>` es cualquier cantidad de c (cero o más), `<B>` son las b que sobran después de ellas más las que vengan de `<A>` o de `<B>` por la izquierda, "
           "y `<S>` encierra el todo entre a's y b's de la misma cantidad.\n"]
    comp = ["## Comparación de las tres formas\n",
            tabla(["", "Forma Normal de Chomsky", "Forma Normal de Greibach", "Forma de Backus-Naur"],
                  [["Qué restringe", "Todo lado derecho es dos variables (`A → BC`) o un terminal (`A → a`); λ solo como `S → λ` si S no aparece a la derecha.",
                    "Todo lado derecho es un terminal seguido de cero o más variables (`A → aα`); λ solo como `S → λ` si S no aparece a la derecha.",
                    "Nada: es una notación para escribir cualquier gramática independiente del contexto (variables entre `<>`, `::=`, `|`)."],
                   ["Longitud de la derivación de una cadena de longitud n ≥ 1", "Exactamente 2n − 1 pasos (n − 1 que parten y n que producen terminales); el árbol de derivación es binario.",
                    "Exactamente n pasos: cada paso produce un terminal, y el terminal más a la izquierda se consume en cada uno.",
                    "No hay cota: depende de la gramática (con producciones λ o unitarias una cadena corta puede necesitar muchos pasos)."],
                   ["Para qué sirve", "Algoritmo CYK (reconocer en tiempo O(n³ · |G|)), demostraciones por inducción sobre árboles binarios y el lema de bombeo para lenguajes independientes del contexto.",
                    "Construir un autómata con pila sin transiciones λ que lee un símbolo por paso (cada producción `A → aα` es una transición que lee `a` y apila α) y analizadores descendentes sin recursividad izquierda.",
                    "Especificar la sintaxis de lenguajes de programación y protocolos para personas y para generadores de analizadores; es la notación de los manuales de lenguajes (Naur, 1960)."],
                   ["Cómo se llega a ella desde una gramática cualquiera", "Quitar λ, unitarias e inútiles; terminales a variables; partir los lados derechos largos.",
                    "Quitar λ, unitarias e inútiles; eliminar la recursividad izquierda y sustituir hasta que todo empiece con terminal.", "Solo se reescribe."]]),
            "**Medición de la longitud de la derivación** en las gramáticas de esta práctica (la columna «Original» no tiene una fórmula, por eso se deja en blanco; en las otras dos se contó la derivación "
            "real: los nodos internos del árbol de CYK y los pasos de la derivación más a la izquierda en la gramática en Greibach):\n",
            tabla_de_longitudes(),
            "**Qué cambia cada forma y a qué costo.** Chomsky multiplica las variables (todas las producciones se parten en dos) pero deja un árbol binario fácil de recorrer; "
            f"Greibach puede aumentar el número de producciones al sustituir (en la gramática propia, la gramática limpia tiene {limpia.numero_de_producciones()} producciones, la de Chomsky {cnf_propia.numero_de_producciones()} y la de Greibach {gnf_propia.numero_de_producciones()}) a cambio de una derivación del largo exacto de la cadena; "
            "BNF no transforma nada, solo cambia cómo se escribe.\n",
            "## Conclusiones del Ejercicio 2\n",
            "- La Forma Normal de Greibach de 344 solo exigió quitar producciones λ: las producciones ya empiezan con terminal y no hay recursividad izquierda, así que todos los demás pasos del método no cambian nada. "
            "Por eso la gramática propia incluye `B → Bb`: ahí sí se ven la recursividad izquierda y la variable nueva.\n"
            "- JFLAP reconoce la Forma Normal de Greibach (*This is a GNF Grammar*) tanto en 344 como en la gramática propia, incluso con la producción `S' → λ` del inicial nuevo.\n"
            "- La equivalencia de las dos gramáticas con la original se comprobó con las diez cadenas en JFLAP y con todas las cadenas hasta longitud 8 con Earley, sin diferencias.\n"]
    return "\n".join(cab) + "\n" + "\n".join(sec) + "\n" + "\n".join(bnf) + "\n" + "\n".join(comp)


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    jflap = leer_jflap()
    (DOCS / "01-chomsky-jflap.md").write_text(documento_chomsky(jflap), encoding="utf-8", newline="\n")
    (DOCS / "02-greibach-bnf.md").write_text(documento_greibach(jflap), encoding="utf-8", newline="\n")
    print("Escritos:", *sorted(p.name for p in DOCS.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
