import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Hook PostToolUse: revisa cada archivo .java que la IA escribe o edita.
 * Si encuentra algo, sale con código 2 y la IA recibe el aviso para corregirlo.
 */
public class ComprobarJava {

    private record Regla(Pattern patron, String aviso) {}

    private static final List<Regla> REGLAS = List.of(
            new Regla(Pattern.compile("System\\.(out|err)\\."), "usa SLF4J en lugar de System.out/err"),
            new Regla(Pattern.compile("\\.printStackTrace\\(\\)"), "registra la excepción con el logger"),
            new Regla(Pattern.compile("^\\s*import\\s+(static\\s+)?[\\w.]+\\.\\*;"), "evita imports con comodín"),
            new Regla(Pattern.compile("catch\\s*\\([^)]*\\)\\s*\\{\\s*}"), "no dejes un catch vacío"));

    public static void main(String[] args) throws IOException {
        String entrada = new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
        var campo = Pattern.compile("\"file_path\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"").matcher(entrada);
        if (!campo.find()) return;

        String ruta = campo.group(1).replace("\\\\", "\\").replace("\\/", "/");
        Path archivo = Path.of(ruta);
        if (!ruta.endsWith(".java") || ruta.replace('\\', '/').contains("/src/test/") || !Files.exists(archivo)) return;

        List<String> avisos = new ArrayList<>();
        List<String> lineas = Files.readAllLines(archivo, StandardCharsets.UTF_8);
        for (int i = 0; i < lineas.size(); i++) {
            for (Regla regla : REGLAS) {
                if (regla.patron().matcher(lineas.get(i)).find()) {
                    avisos.add(archivo.getFileName() + ":" + (i + 1) + " " + regla.aviso());
                }
            }
        }
        if (avisos.isEmpty()) return;

        var salida = new PrintStream(System.err, true, StandardCharsets.UTF_8);
        salida.println("Corrige estas reglas del equipo:");
        avisos.forEach(salida::println);
        System.exit(2);
    }
}
