// Dibuja cada autómata de pilas/ con el propio panel de JFLAP 7.1 (gui.viewer.AutomatonPane, el mismo que muestra
// la ventana de edición y de simulación) y lo guarda como PNG en evidencias/practica6/jflap/<archivo>.png.
// El panel se dibuja sobre una imagen: JFLAP lee el .jff, coloca los estados en las coordenadas del archivo y pinta las
// transiciones con la etiqueta «lee, retira; apila» (λ es la cadena vacía) y el estado inicial con el triángulo.
// Hace falta un escritorio (no se puede usar -Djava.awt.headless=true).
//
// Uso, desde la raíz del repositorio (Java 8):
//   jjs -J-Dfile.encoding=UTF-8 -cp RUTA/JFLAP7.1.jar herramientas/jflap_capturas_practica6.js
var Codec = Java.type("file.XMLCodec"), File = Java.type("java.io.File");
var AutomatonPane = Java.type("gui.viewer.AutomatonPane");
var JFrame = Java.type("javax.swing.JFrame"), SwingUtilities = Java.type("javax.swing.SwingUtilities"), Runnable = Java.type("java.lang.Runnable");
var BufferedImage = Java.type("java.awt.image.BufferedImage"), ImageIO = Java.type("javax.imageio.ImageIO");
var Color = Java.type("java.awt.Color"), Thread = Java.type("java.lang.Thread");
var Files = Java.type("java.nio.file.Files"), Paths = Java.type("java.nio.file.Paths");
var UTF8 = Java.type("java.nio.charset.StandardCharsets").UTF_8;
var base = "pilas/", salida = "evidencias/practica6/jflap/";
Files.createDirectories(Paths.get(salida));

function enHiloDeSwing(f) {
  var r = [null];
  SwingUtilities.invokeAndWait(new Runnable({ run: function () { r[0] = f(); } }));
  return r[0];
}
var lineas = Files.readAllLines(Paths.get(base + "manifiesto.txt"), UTF8);
for (var i = 0; i < lineas.size(); i++) {
  var fila = String(lineas.get(i)).split("\t"), archivo = fila[1];
  var pda = new Codec().decode(new File(base + archivo), null);
  var estados = pda.getStates(), maxX = 0, maxY = 0;
  for (var j = 0; j < estados.length; j++) {
    var p = estados[j].getPoint();
    maxX = Math.max(maxX, p.x); maxY = Math.max(maxY, p.y);
  }
  var ancho = Math.max(520, maxX + 190), alto = Math.max(300, maxY + 170);
  var panel = enHiloDeSwing(function () {
    var v = new AutomatonPane(pda), f = new JFrame(archivo);
    f.getContentPane().add(v);
    f.setSize(ancho, alto); f.setLocation(40, 40); f.setVisible(true);
    return { v: v, f: f };
  });
  Thread.sleep(700);
  enHiloDeSwing(function () {
    var c = panel.v, w = c.getWidth(), h = c.getHeight();
    var img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB), g = img.createGraphics();
    g.setColor(Color.WHITE); g.fillRect(0, 0, w, h); c.paint(g); g.dispose();
    ImageIO.write(img, "png", new File(salida + archivo.replace(/\.jff$/, "") + ".png"));
    panel.f.dispose();
    return null;
  });
  print("CAPTURA\t" + salida + archivo.replace(/\.jff$/, "") + ".png");
}
