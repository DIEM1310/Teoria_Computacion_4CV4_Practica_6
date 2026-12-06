// Ejecuta con las clases de JFLAP 7.1 (sin abrir la ventana) lo que pide el Ejercicio 1 de la Práctica 6:
//   Input -> Step by State / Fast Run de un autómata con pila (automata.pda.PDAStepByStateSimulator: un paso es una transición),
//   con el criterio de aceptación de cada ejercicio (por estado final o por pila vacía).
// Para cada autómata de pilas/manifiesto.txt imprime
//   SIM <clave> <cadena> <acepta|rechaza> <ok|DISCREPA>   el veredicto de JFLAP frente al esperado (cadenas.txt)
//   GEN <clave> <cadena> <k> <configuraciones>             las configuraciones (estado, entrada pendiente, pila) a las
//                                                         que llega JFLAP en exactamente k pasos, sin repetidas; la
//                                                         pila se escribe con el tope a la derecha (como pila.py)
//   RESUMEN ...                                            cuántas coincidieron
// Las cadenas de las líneas GEN son las de pilas/trazas.txt.
//
// Uso, desde la raíz del repositorio (Java 8; jjs es el intérprete de JavaScript de Java 8):
//   jjs -J-Djava.awt.headless=true -J-Dfile.encoding=UTF-8 -cp RUTA/JFLAP7.1.jar herramientas/jflap_practica6.js
// Antes hay que haber corrido  python herramientas/generar_practica6.py.
//
// El constructor de PDAStepByStateSimulator abre un cuadro de diálogo (Accept by: Final State / Empty Stack) y el
// de JFLAP, sin ventana, lanzaría una excepción: por eso el simulador se crea sin pasar por el
// constructor (sun.misc.Unsafe.allocateInstance), se le asigna el autómata y se elige el criterio con los mismos
// métodos públicos que usa la interfaz (setAcceptByFinalState / setAcceptByEmptyStack).
var base = "pilas/";
var Codec = Java.type("file.XMLCodec"), File = Java.type("java.io.File");
var Files = Java.type("java.nio.file.Files"), Paths = Java.type("java.nio.file.Paths");
var UTF8 = Java.type("java.nio.charset.StandardCharsets").UTF_8;
var HashSet = Java.type("java.util.HashSet");
var LAMBDA = "λ";
var LIMITE_GENERACIONES = 400, LIMITE_CONFIGURACIONES = 6000;

var unsafe = (function () {
  var f = Java.type("sun.misc.Unsafe").class.getDeclaredField("theUnsafe");
  f.setAccessible(true);
  return f.get(null);
})();
var SimClase = Java.type("automata.pda.PDAStepByStateSimulator").class;
var campoAutomata = Java.type("automata.AutomatonSimulator").class.getDeclaredField("myAutomaton");
var campoConfiguraciones = Java.type("automata.AutomatonSimulator").class.getDeclaredField("myConfigurations");
campoAutomata.setAccessible(true);
campoConfiguraciones.setAccessible(true);

function simulador(pda, criterio) {
  var s = unsafe.allocateInstance(SimClase);
  campoAutomata.set(s, pda);
  campoConfiguraciones.set(s, new HashSet());
  if (criterio == "estado_final") s.setAcceptByFinalState(); else s.setAcceptByEmptyStack();
  return s;
}
function lineas(nombre) {
  var l = Files.readAllLines(Paths.get(base + nombre), UTF8), r = [];
  for (var i = 0; i < l.size(); i++) { var t = String(l.get(i)); if (t.length > 0) r.push(t); }
  return r;
}
function cadena(t) { return t == LAMBDA ? "" : t; }
function texto(t) { return t == "" ? LAMBDA : t; }
// Una configuración de JFLAP como «(estado,pendiente,pila)»; el CharacterStack se imprime con el tope a la izquierda.
function como_texto(c) {
  var pila = String(c.getStack()).split("").reverse().join("");
  return "(" + c.getCurrentState().getName() + "," + texto(String(c.getUnprocessedInput())) + "," + texto(pila) + ")";
}
// Todas las configuraciones a las que llega JFLAP en k pasos, sin repetir las que ya vio (como pila.py).
function generaciones(sim, w) {
  var vistas = {}, salida = [], frontera = [], ini = sim.getInitialConfigurations(w), total = 0;
  for (var i = 0; i < ini.length; i++) { var t = como_texto(ini[i]); if (!vistas[t]) { vistas[t] = true; frontera.push(ini[i]); } }
  while (frontera.length > 0 && salida.length < LIMITE_GENERACIONES && total < LIMITE_CONFIGURACIONES) {
    salida.push(frontera.map(como_texto).sort());
    total += frontera.length;
    var nueva = [];
    for (var j = 0; j < frontera.length; j++) {
      var s = sim.stepConfiguration(frontera[j]);
      for (var m = 0; m < s.size(); m++) {
        var u = como_texto(s.get(m));
        if (!vistas[u]) { vistas[u] = true; nueva.push(s.get(m)); }
      }
    }
    frontera = nueva;
  }
  return salida;
}

var manifiesto = lineas("manifiesto.txt").map(function (l) { return l.split("\t"); });
var trazas = {};
lineas("trazas.txt").forEach(function (l) { var p = l.split("\t"); (trazas[p[0]] = trazas[p[0]] || []).push(cadena(p[1])); });
var total = 0, bien = 0;
manifiesto.forEach(function (fila) {
  var clave = fila[0], archivo = fila[1], criterio = fila[2];
  var pda = new Codec().decode(new File(base + archivo), null);
  var sim = simulador(pda, criterio);
  print("AUTOMATA\t" + clave + "\t" + archivo + "\t" + criterio + "\testados=" + pda.getStates().length + "\ttransiciones=" + pda.getTransitions().length);
  var local = 0, casos = lineas(clave + "_cadenas.txt");
  casos.forEach(function (l) {
    var p = l.split("\t"), w = cadena(p[0]), esperado = p[1] == "dentro";
    var acepta = sim.simulateInput(w) ? true : false;
    var ok = acepta == esperado;
    total++; bien += ok ? 1 : 0; local += ok ? 1 : 0;
    print("SIM\t" + clave + "\t" + texto(w) + "\t" + (acepta ? "acepta" : "rechaza") + "\t" + (ok ? "ok" : "DISCREPA"));
  });
  print("RESUMEN\t" + clave + "\t" + local + " de " + casos.length + " cadenas como se esperaba");
  (trazas[clave] || []).forEach(function (w) {
    var gens = generaciones(sim, w);
    for (var k = 0; k < gens.length; k++) print("GEN\t" + clave + "\t" + texto(w) + "\t" + k + "\t" + gens[k].join(" "));
  });
});
print("TOTAL\t" + bien + " de " + total + " cadenas como se esperaba");
