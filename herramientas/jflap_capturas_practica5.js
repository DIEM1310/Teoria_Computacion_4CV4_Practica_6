// Captura, con los propios paneles de JFLAP 7.1, lo que muestra su interfaz en el Ejercicio 1 y 2 de la Práctica 5:
//   * la gramática capturada (GrammarInputPane),
//   * Test for Grammar Type (el mensaje de GrammarTypeTestAction),
//   * cada etapa de Transform Grammar (LambdaPane, UnitPane, UselessPane y ChomskyPane, cada una con «doAll»);
//     una etapa solo se captura si la gramática tiene algo que quitar.
// CYK Parse no se automatiza: su panel necesita que se escriba la cadena y se avance a mano, así que esa captura
// se toma en la interfaz de JFLAP (ver PENDIENTES.md).
// Los paneles se dibujan sobre una imagen (no hace falta tener la ventana a la vista) y se guardan como PNG en
// evidencias/practica5/jflap/. Hace falta un escritorio (no se puede usar -Djava.awt.headless=true).
//
// Uso, desde la raíz del repositorio (Java 8):
//   jjs -J-Dfile.encoding=UTF-8 -cp RUTA/JFLAP7.1.jar herramientas/jflap_capturas_practica5.js
var Codec = Java.type("file.XMLCodec"), File = Java.type("java.io.File");
var GIP = Java.type("gui.grammar.GrammarInputPane"), GEnv = Java.type("gui.environment.GrammarEnvironment");
var TipoAction = Java.type("gui.action.GrammarTypeTestAction");
var LambdaPane = Java.type("gui.grammar.transform.LambdaPane"), UnitPane = Java.type("gui.grammar.transform.UnitPane");
var UselessPane = Java.type("gui.grammar.transform.UselessPane"), ChomskyPane = Java.type("gui.grammar.transform.ChomskyPane");
var JFrame = Java.type("javax.swing.JFrame"), JDialog = Java.type("javax.swing.JDialog"), JLabel = Java.type("javax.swing.JLabel");
var SwingUtilities = Java.type("javax.swing.SwingUtilities"), Window = Java.type("java.awt.Window"), Thread = Java.type("java.lang.Thread");
var BufferedImage = Java.type("java.awt.image.BufferedImage"), ImageIO = Java.type("javax.imageio.ImageIO");
var Color = Java.type("java.awt.Color"), Container = Java.type("java.awt.Container"), Runnable = Java.type("java.lang.Runnable");
var Production = Java.type("grammar.Production"), UnboundGrammar = Java.type("grammar.UnboundGrammar");
var Files = Java.type("java.nio.file.Files"), Paths = Java.type("java.nio.file.Paths");

var base = "gramaticas/", salida = "evidencias/practica5/jflap/";
Files.createDirectories(Paths.get(salida));

function enHiloDeSwing(f) {
  var r = [null];
  SwingUtilities.invokeAndWait(new Runnable({ run: function () { r[0] = f(); } }));
  return r[0];
}
function campoDeTipo(obj, tipo) {
  var cl = obj.getClass();
  while (cl != null) {
    var fs = cl.getDeclaredFields();
    for (var i = 0; i < fs.length; i++) {
      if (tipo.isAssignableFrom(fs[i].getType())) { fs[i].setAccessible(true); return fs[i].get(obj); }
    }
    cl = cl.getSuperclass();
  }
  return null;
}
function guardar(componente, nombre) {
  enHiloDeSwing(function () {
    var w = Math.max(1, componente.getWidth()), h = Math.max(1, componente.getHeight());
    var img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
    var g = img.createGraphics();
    g.setColor(Color.WHITE); g.fillRect(0, 0, w, h);
    componente.paint(g);
    g.dispose();
    ImageIO.write(img, "png", new File(salida + nombre + ".png"));
    return null;
  });
  print("CAPTURA\t" + salida + nombre + ".png");
}
// Pone el panel en una ventana del tamaño dado y espera a que se acomode.
function mostrar(panel, titulo, ancho, alto) {
  var marco = enHiloDeSwing(function () {
    var f = new JFrame(titulo);
    f.getContentPane().add(panel);
    f.setSize(ancho, alto);
    f.setLocation(40, 40);
    f.setVisible(true);
    return f;
  });
  Thread.sleep(700);
  return marco;
}
// Agranda la ventana para que se vean todas las producciones (la tabla de JFLAP, si no, se desplaza).
function ajustar(marco, filas) {
  var alto = Math.min(1150, 250 + 31 * filas);
  enHiloDeSwing(function () { marco.setSize(1000, alto); marco.validate(); return null; });
  Thread.sleep(600);
}
function filasDe(g) { return g.getProductions().length; }
function cerrar(marco) { enHiloDeSwing(function () { marco.dispose(); return null; }); }
function ambiente(g) { return enHiloDeSwing(function () { return new GEnv(new GIP(g)); }); }
function inicial(g, s) { var h = new UnboundGrammar(); var ps = g.getProductions(); for (var i = 0; i < ps.length; i++) h.addProduction(ps[i]); h.setStartVariable(s); return h; }
function texto(g) {
  var ps = g.getProductions(), s = [];
  for (var i = 0; i < ps.length; i++) s.push(ps[i].getLHS() + "->" + (ps[i].getRHS() == "" ? "λ" : ps[i].getRHS()));
  return s.join(" ; ");
}

// Test for Grammar Type: se ejecuta la acción real de JFLAP y se lee el diálogo que abre.
function tipo(grammar, nombre) {
  var env = ambiente(grammar);
  var hilo = new Thread(new Runnable({ run: function () { try { new TipoAction(env).actionPerformed(null); } catch (e) { print("ERR tipo " + e); } } }));
  hilo.start();
  for (var i = 0; i < 80; i++) {
    Thread.sleep(100);
    var ws = Window.getWindows();
    for (var j = 0; j < ws.length; j++) {
      if (ws[j] instanceof JDialog && ws[j].isVisible()) {
        var d = ws[j], mensajes = [];
        (function buscar(c) {
          if (c instanceof JLabel && c.getText() != null) mensajes.push(String(c.getText()));
          if (c instanceof Container) { var h = c.getComponents(); for (var k = 0; k < h.length; k++) buscar(h[k]); }
        })(d.getContentPane());
        Thread.sleep(300);
        guardar(d.getContentPane(), nombre + "_tipo");
        print("TIPO\t" + nombre + "\t" + mensajes.join(" | "));
        enHiloDeSwing(function () { d.dispose(); return null; });
        return;
      }
    }
  }
  print("TIPO\t" + nombre + "\t(sin respuesta)");
}

// Una etapa de Transform Grammar: abre el panel, aplica «doAll» y captura el resultado.
function etapa(clase, tipoControlador, grammar, inicialDe, nombre, titulo) {
  var env = ambiente(grammar);
  var panel = enHiloDeSwing(function () { return new clase(env, grammar); });
  var marco = mostrar(panel, titulo, 1000, 560);
  var ctrl = campoDeTipo(panel, Java.type(tipoControlador).class);
  ajustar(marco, filasDe(grammar));
  guardar(panel, nombre + "_antes");
  enHiloDeSwing(function () { ctrl.doAll(); return null; });
  Thread.sleep(700);
  var resultado = inicial(panel.getGrammar(), inicialDe);
  ajustar(marco, Math.max(filasDe(grammar), filasDe(resultado)));
  guardar(panel, nombre);
  cerrar(marco);
  print("ETAPA\t" + nombre + "\t" + texto(resultado));
  return resultado;
}

function hayLambda(g) { var ps = g.getProductions(); for (var i = 0; i < ps.length; i++) if (ps[i].getRHS() == "") return true; return false; }
function hayUnitarias(g) { var ps = g.getProductions(); for (var i = 0; i < ps.length; i++) { var r = String(ps[i].getRHS()); if (r.length == 1 && r == r.toUpperCase() && r != r.toLowerCase()) return true; } return false; }
function hayInutiles(g, ini) {
  var h = inicial(g, ini), USE = Java.type("grammar.UselessProductionRemover");
  return USE.getUselessVariables(h, USE.getVariableDependencyGraph(h)).length > 0;
}

function gramatica(clave) {
  print("=== " + clave);
  var g0 = new Codec().decode(new File(base + clave + "_original.jff"), null);
  var ini = g0.getStartVariable();
  // la gramática capturada
  var envCaptura = ambiente(g0);
  var pane = enHiloDeSwing(function () { return new GIP(g0); });
  var marco = mostrar(pane, "Grammar: " + clave, 700, 380);
  guardar(pane, clave + "_1_gramatica");
  cerrar(marco);
  tipo(g0, clave + "_1_gramatica");
  // Una etapa solo se captura si la gramática tiene algo que quitar.
  var g = g0;
  if (hayLambda(g)) g = etapa(LambdaPane, "gui.grammar.transform.LambdaController", g, ini, clave + "_2_lambda", "Remove lambda productions: " + clave);
  else print("ETAPA	" + clave + "_2_lambda	(no hay producciones lambda: no hay nada que hacer)");
  if (hayUnitarias(g)) g = etapa(UnitPane, "gui.grammar.transform.UnitController", g, ini, clave + "_3_unitarias", "Remove unit productions: " + clave);
  else print("ETAPA	" + clave + "_3_unitarias	(no hay producciones unitarias: no hay nada que hacer)");
  if (hayInutiles(g, ini)) g = etapa(UselessPane, "gui.grammar.transform.UselessController", g, ini, clave + "_4_inutiles", "Remove useless productions: " + clave);
  else print("ETAPA	" + clave + "_4_inutiles	(no hay simbolos inutiles: no hay nada que hacer)");
  var g3 = g;
  // Chomsky
  var env = ambiente(g3);
  var chomsky = enHiloDeSwing(function () { return new ChomskyPane(env, g3); });
  var m = mostrar(chomsky, "Convert to CNF: " + clave, 1000, 560);
  ajustar(m, filasDe(g3));
  guardar(chomsky, clave + "_5_chomsky_antes");
  enHiloDeSwing(function () { chomsky.doAll(); return null; });
  Thread.sleep(700);
  var g4 = inicial(chomsky.getGrammar(), ini);
  ajustar(m, Math.max(filasDe(g3), filasDe(g4)) + 6);
  guardar(chomsky, clave + "_5_chomsky");
  cerrar(m);
  print("ETAPA\t" + clave + "_5_chomsky\t" + texto(g4));
}

["ej341", "ej343", "propia"].forEach(gramatica);

// Forma Normal de Greibach: Test for Grammar Type sobre la gramática que se obtuvo a mano.
["ej344", "propia"].forEach(function (clave) {
  var g = new Codec().decode(new File(base + clave + "_gnf.jff"), null);
  tipo(g, clave + "_gnf");
});
java.lang.System.exit(0);
