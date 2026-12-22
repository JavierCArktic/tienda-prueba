// Una neurona aprendiendo, paso a paso y sin librerías. Ejecutar: java UnaNeurona.java
public class UnaNeurona {

    static double sigmoide(double z) {
        return 1 / (1 + Math.exp(-z));
    }

    public static void main(String[] args) {
        double tamano = 0.8;   // 800 líneas cambiadas, en miles
        double tests = 0;      // no toca tests
        double real = 1;       // aquel cambio acabó dando un fallo

        double w1 = 1.0, w2 = -1.0, sesgo = 0.0, ritmo = 0.5;

        for (int paso = 0; paso <= 3; paso++) {
            double salida = sigmoide(w1 * tamano + w2 * tests + sesgo);
            double perdida = -Math.log(salida); // válida porque el valor real es 1
            System.out.printf("paso %d: w1=%.3f w2=%.3f sesgo=%.3f salida=%.3f perdida=%.3f%n",
                    paso, w1, w2, sesgo, salida, perdida);
            double error = salida - real;
            w1 -= ritmo * error * tamano;
            w2 -= ritmo * error * tests;
            sesgo -= ritmo * error;
        }
    }
}
