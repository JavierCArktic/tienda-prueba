import java.util.Random;

/** Red neuronal desde cero: 2 entradas, 4 neuronas ocultas, 1 salida. Aprende XOR. */
public class RedXor {
    static final int OCULTAS = 4;

    static double sigmoide(double x) { return 1.0 / (1.0 + Math.exp(-x)); }

    public static void main(String[] args) {
        double[][] x = {{0, 0}, {0, 1}, {1, 0}, {1, 1}};
        double[] y = {0, 1, 1, 0};

        // Pesos y sesgos: empiezan al azar
        Random azar = new Random(42);
        double[][] w1 = new double[OCULTAS][2];
        double[] b1 = new double[OCULTAS];
        double[] w2 = new double[OCULTAS];
        double b2 = 0, tasa = 0.5;
        for (int j = 0; j < OCULTAS; j++) {
            w1[j][0] = azar.nextGaussian();
            w1[j][1] = azar.nextGaussian();
            w2[j] = azar.nextGaussian();
        }

        for (int epoch = 1; epoch <= 10_000; epoch++) {
            double error = 0;
            for (int i = 0; i < x.length; i++) {
                // 1. Propagación hacia delante: calcular la respuesta
                double[] h = new double[OCULTAS];
                double z = b2;
                for (int j = 0; j < OCULTAS; j++) {
                    h[j] = sigmoide(w1[j][0] * x[i][0] + w1[j][1] * x[i][1] + b1[j]);
                    z += w2[j] * h[j];
                }
                double salida = sigmoide(z);
                error += Math.pow(salida - y[i], 2);

                // 2. Retropropagación: cuánto contribuyó cada peso al error
                double dSalida = (salida - y[i]) * salida * (1 - salida);
                for (int j = 0; j < OCULTAS; j++) {
                    double dOculta = dSalida * w2[j] * h[j] * (1 - h[j]);
                    // 3. Descenso de gradiente: mover cada peso para errar menos
                    w2[j]    -= tasa * dSalida * h[j];
                    w1[j][0] -= tasa * dOculta * x[i][0];
                    w1[j][1] -= tasa * dOculta * x[i][1];
                    b1[j]    -= tasa * dOculta;
                }
                b2 -= tasa * dSalida;
            }
            if (epoch % 2000 == 0) System.out.printf("epoch %d, error %.5f%n", epoch, error / x.length);
        }

        for (double[] e : x) {
            double z = b2;
            for (int j = 0; j < OCULTAS; j++) {
                z += w2[j] * sigmoide(w1[j][0] * e[0] + w1[j][1] * e[1] + b1[j]);
            }
            System.out.printf("%.0f XOR %.0f -> %.3f%n", e[0], e[1], sigmoide(z));
        }
    }
}
