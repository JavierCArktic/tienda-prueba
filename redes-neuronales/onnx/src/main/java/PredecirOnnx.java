import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtException;
import ai.onnxruntime.OrtSession;

import java.util.Map;

/** Carga el modelo entrenado en Python y lo usa desde Java. En Spring sería un @Service. */
public class PredecirOnnx implements AutoCloseable {

    private final OrtEnvironment entorno = OrtEnvironment.getEnvironment();
    private final OrtSession sesion;

    public PredecirOnnx(String rutaModelo) throws OrtException {
        this.sesion = entorno.createSession(rutaModelo, new OrtSession.SessionOptions());
    }

    public float probabilidadDeFallo(int archivos, int lineas, boolean conTests) throws OrtException {
        float[][] datos = {{archivos, lineas, conTests ? 1f : 0f}};
        String nombreEntrada = sesion.getInputNames().iterator().next();
        try (var tensor = OnnxTensor.createTensor(entorno, datos);
             var resultado = sesion.run(Map.of(nombreEntrada, tensor))) {
            float[][] probabilidades = (float[][]) resultado.get(1).getValue();
            return probabilidades[0][1];
        }
    }

    @Override
    public void close() throws OrtException {
        sesion.close();
    }

    public static void main(String[] args) throws OrtException {
        try (var modelo = new PredecirOnnx("modelo.onnx")) {
            System.out.printf("Cambio pequeno con tests: %.2f%n", modelo.probabilidadDeFallo(2, 40, true));
            System.out.printf("Cambio grande sin tests:  %.2f%n", modelo.probabilidadDeFallo(25, 1000, false));
        }
    }
}
