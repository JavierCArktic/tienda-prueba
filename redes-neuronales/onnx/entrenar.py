"""Entrena una red pequeña y la exporta a ONNX para usarla desde Java.

Los datos son INVENTADOS: simulan si una build falla según el tamaño del cambio.
Sustitúyelos por el historial real de tu CI antes de sacar conclusiones.

    pip install numpy scikit-learn skl2onnx
    python entrenar.py
"""
import numpy as np
from skl2onnx import to_onnx
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

azar = np.random.default_rng(42)
n = 4000
archivos = azar.integers(1, 30, n)
lineas = azar.integers(5, 1200, n)
con_tests = azar.integers(0, 2, n)

riesgo = 0.12 * archivos + 0.004 * lineas - 2.0 * con_tests - 2.5
falla = (azar.random(n) < 1 / (1 + np.exp(-riesgo))).astype(int)

X = np.column_stack([archivos, lineas, con_tests]).astype(np.float32)
X_train, X_test, y_train, y_test = train_test_split(X, falla, test_size=0.2, random_state=42)

# El escalado va dentro del modelo: así Java envía los valores sin transformar
modelo = make_pipeline(
    StandardScaler(),
    MLPClassifier(hidden_layer_sizes=(16, 8), max_iter=600, random_state=42),
)
modelo.fit(X_train, y_train)
print(f"Acierto en datos no vistos: {modelo.score(X_test, y_test):.2%}")
print(f"Acierto respondiendo siempre lo mayoritario: {max(y_test.mean(), 1 - y_test.mean()):.2%}")

exportado = to_onnx(modelo, X_train[:1], options={"zipmap": False})
exportado.ir_version = 10  # para que lo lean también versiones algo anteriores de ONNX Runtime
with open("modelo.onnx", "wb") as f:
    f.write(exportado.SerializeToString())
print("Guardado modelo.onnx")
