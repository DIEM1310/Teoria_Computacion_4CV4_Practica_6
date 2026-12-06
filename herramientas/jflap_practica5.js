// Ejecuta con las clases de JFLAP 7.1 (sin abrir la ventana) lo que pide el Ejercicio 1 de la Práctica 5:
//   Test for Grammar Type  -> grammar.GrammarChecker
//   Transform Grammar      -> grammar.LambdaProductionRemover, UnitProductionRemover, UselessProductionRemover, CNFConverter
//   Multiple Brute Force Parse -> grammar.parse.BruteParser
//   CYK Parse              -> grammar.parse.CYKParser
// y guarda la gramática transformada por JFLAP como gramaticas/<clave>_cnf_jflap.jff.
//
// Uso, desde la raíz del repositorio (Java 8; jjs es el intérprete de JavaScript de Java 8):
//   jjs -J-Djava.awt.headless=true -J-Dfile.encoding=UTF-8 -cp RUTA/JFLAP7.1.jar herramientas/jflap_practica5.js
// Antes hay que haber corrido  python herramientas/generar_practica5.py  para que existan los .jff y las cadenas.
var base = "gramaticas/";
var Codec = Java.type("file.XMLCodec"), File = Java.type("java.io.File");
var LR = Java.type("grammar.LambdaProductionRemover"), UR = Java.type("grammar.UnitProductionRemover");
var USE = Java.type("grammar.UselessProductionRemover"), CNF = Java.type("grammar.CNFConverter");
var GC = Java.type("grammar.GrammarChecker"), BP = Java.type("grammar.parse.BruteParser");
var CYK = Java.type("grammar.parse.CYKParser"), CFG = Java.type("grammar.cfg.ContextFreeGrammar"), UnboundGrammar = Java.type("grammar.UnboundGrammar"), Production = Java.type("grammar.Production");
var Files = Java.type("java.nio.file.Files"), Paths = Java.type("java.nio.file.Paths");
var UTF8 = Java.type("java.nio.charset.StandardCharsets").UTF_8;
var Thread = Java.type("java.lang.Thread");
var LAMBDA = "λ";

function leer(nombre) { return new Codec().decode(new File(base + nombre), null); }
function texto(g) {
  var ps = g.getProductions(), s = [];
  for (var i = 0; i < ps.length; i++) s.push(ps[i].getLHS() + " -> " + (ps[i].getRHS() == "" ? LAMBDA : ps[i].getRHS()));
  return s.join(" ; ");
}
function cadenas(clave) {
  var lineas = Files.readAllLines(Paths.get(base + clave + "_cadenas.txt"), UTF8), r = [];
  for (var i = 0; i < lineas.size(); i++) {
    var p = String(lineas.get(i)).split("\t");
    if (p.length == 2) r.push({ w: p[0], dentro: p[1] == "dentro" });
  }
  return r;
}
// Brute Force Parse con un tope de tiempo (JFLAP no se detiene solo en algunas gramaticas con λ).
function brute(g, w) {
  var p;
  try { p = BP.get(g, w); } catch (e) { return { acepta: false, terminado: true, nodos: 0, simbolo: true }; }
  p.start();
  var t0 = new Date().getTime();
  while (!p.isFinished() && new Date().getTime() - t0 < 90000) Thread.sleep(5);
  var fin = p.isFinished();
  var ans = p.getAnswer();
  p.pause();
  return { acepta: ans != null, terminado: fin, nodos: p.getTotalNodeCount() };
}
function multiple(g, lista, etiqueta) {
  var bien = 0;
  for (var i = 0; i < lista.length; i++) {
    var r = brute(g, lista[i].w);
    var ok = r.acepta == lista[i].dentro;
    bien += ok ? 1 : 0;
    print("  BRUTE\t" + etiqueta + "\t" + lista[i].w + "\t" + (r.acepta ? "acepta" : "rechaza") + "\t" + (ok ? "ok" : "DISCREPA") + (r.terminado ? "" : "\t(tope de tiempo)"));
  }
  print("  BRUTE\t" + etiqueta + "\tresultado: " + bien + " de " + lista.length + " cadenas como se esperaba");
}
// Las clases de JFLAP devuelven la gramática sin símbolo inicial; la interfaz se lo vuelve a poner.
function conInicial(g, inicial) {
  var h = new CFG();
  var ps = g.getProductions();
  for (var i = 0; i < ps.length; i++) h.addProduction(ps[i]);
  h.setStartVariable(inicial);
  return h;
}
// La ventana «Convert to CNF» de JFLAP aplica, producción por producción, determinalize (terminales a variables)
// y replacements (lados derechos largos a pares de variables) hasta que todas están en Forma Normal de Chomsky.
function aCNF(g, inicial) {
  var conv = new CNF(g), pendientes = [], listas = [];
  var ps = g.getProductions();
  for (var i = 0; i < ps.length; i++) pendientes.push(ps[i]);
  var vueltas = 0;
  while (pendientes.length > 0 && vueltas++ < 500) {
    var p = pendientes.shift();
    if (conv.isChomsky(p)) { listas.push(p); continue; }
    var det = conv.determinalize(p);
    var rep = (det.length == 1 && String(det[0]) == String(p)) ? conv.replacements(p) : det;
    for (var j = 0; j < rep.length; j++) pendientes.push(rep[j]);
  }
  // JFLAP nombra las variables nuevas «B(a)», «X1»...: no son de un solo carácter, así que la gramática
  // resultante no puede ser una ContextFreeGrammar con verificación; la ventana usa una sin esa verificación.
  var g4 = new UnboundGrammar();
  // un .jff no guarda el símbolo inicial: JFLAP toma el lado izquierdo de la primera producción
  for (var k = 0; k < listas.length; k++) if (listas[k].getLHS() == inicial) g4.addProduction(listas[k]);
  for (var k = 0; k < listas.length; k++) if (listas[k].getLHS() != inicial) g4.addProduction(listas[k]);
  g4.setStartVariable(inicial);
  return g4;
}
// Misma gramática con los nombres «B(a)», «D(1)»... cambiados por letras sueltas (que no estén en uso).
function renombrar(g, inicial) {
  var ps = g.getProductions(), usados = {}, mapa = {}, libres = "WXYZVUTQPOMLKJIHGFE".split(""), i;
  for (i = 0; i < ps.length; i++) { var t = ps[i].getLHS() + ps[i].getRHS(); for (var c = 0; c < t.length; c++) usados[t.charAt(c)] = true; }
  function nuevo(n) { if (!(n in mapa)) { var l; do { l = libres.shift(); } while (usados[l]); mapa[n] = l; } return mapa[n]; }
  function ren(t) { return String(t).replace(/[A-Z]\([^)]*\)/g, nuevo); }
  var h = new UnboundGrammar();
  for (i = 0; i < ps.length; i++) if (ps[i].getLHS() == inicial) h.addProduction(new Production(ren(ps[i].getLHS()), ren(ps[i].getRHS())));
  for (i = 0; i < ps.length; i++) if (ps[i].getLHS() != inicial) h.addProduction(new Production(ren(ps[i].getLHS()), ren(ps[i].getRHS())));
  return h;
}

["ej341", "ej343", "propia"].forEach(function (clave) {
  print("=== " + clave);
  var g0 = leer(clave + "_original.jff"), lista = cadenas(clave);
  print("TIPO\t" + clave + "\tcontext-free=" + GC.isContextFreeGrammar(g0) + "\tright-linear=" + GC.isRightLinearGrammar(g0) + "\tleft-linear=" + GC.isLeftLinearGrammar(g0));
  print("ETAPA 0 original\t" + texto(g0));
  var lr = new LR(), conj = lr.getCompleteLambdaSet(g0);
  print("  conjunto anulable: " + conj);
  var ini = g0.getStartVariable();
  var g1 = conInicial(lr.getLambdaProductionlessGrammar(g0, conj), ini);
  print("ETAPA 1 sin producciones lambda\t" + texto(g1));
  var ur = new UR(), grafo = ur.getVariableDependencyGraph(g1);
  var g2 = conInicial(ur.getUnitProductionlessGrammar(g1, grafo), ini);
  print("ETAPA 2 sin producciones unitarias\t" + texto(g2));
  var inut = USE.getUselessVariables(g2, USE.getVariableDependencyGraph(g2));
  var g3 = conInicial(USE.getUselessProductionlessGrammar(g2), ini);
  print("  variables inutiles segun JFLAP: " + java.util.Arrays.toString(inut));
  print("ETAPA 3 sin simbolos inutiles\t" + texto(g3));
  var g4 = aCNF(g3, ini);
  print("ETAPA 4 Forma Normal de Chomsky\t" + texto(g4));
  var destino = base + clave + "_cnf_jflap.jff";
  new Codec().encode(g4, new File(destino), null);
  var crudo = String(new java.lang.String(Files.readAllBytes(Paths.get(destino)), UTF8)).split("&#13;").join("");   // JFLAP escribe los fines de línea de Windows como «&#13;»
  Files.write(Paths.get(destino), new java.lang.String(crudo).getBytes(UTF8));
  var chk = []; var ps = g4.getProductions();
  var cnfOk = true; var conv = new CNF(g3);   // g4 tiene nombres con «(»; isChomsky solo mira la forma de cada producción
  for (var i = 0; i < ps.length; i++) if (!conv.isChomsky(ps[i])) cnfOk = false;
  print("TIPO\t" + clave + "_cnf_jflap\tcontext-free=" + GC.isContextFreeGrammar(g4) + "\tchomsky=" + cnfOk);
  multiple(g0, lista, "original");
  multiple(g4, lista, "transformada");
  multiple(renombrar(g4, ini), lista, "transformada con variables de una letra");
  lista.forEach(function (c) {
    var ok = new CYK(g4).solve(c.w) == c.dentro;
    print("  CYK\t" + c.w + "\t" + (c.dentro ? "dentro" : "fuera") + "\t" + (ok ? "ok" : "DISCREPA"));
  });
});

["ej344", "propia"].forEach(function (clave) {
  print("=== GNF " + clave);
  var g = leer(clave + "_gnf.jff"), lista = cadenas(clave);
  print("ETAPA GNF\t" + texto(g));
  print("TIPO\t" + clave + "_gnf\tcontext-free=" + GC.isContextFreeGrammar(g));
  multiple(g, lista, "greibach");
});
