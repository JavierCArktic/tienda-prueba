"""Entrena un modelo que estima qué cambios acabarán necesitando una corrección.

Uso:  python riesgo-pr/entrenar.py --repo /ruta/al/repositorio

Todo ocurre en tu equipo: no se envía nada fuera. Compara una red neuronal pequeña con una
regresión logística y con la regla más simple posible (ordenar por tamaño).
"""
import argparse
import json
import re
import sys
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

import historial as h

TRAMO = re.compile(r'^@@ -(\d+)(?:,(\d+))? ', re.MULTILINE)


def origen_de_cada_arreglo(repo, cambios):
    """Para cada corrección, busca qué cambios anteriores escribieron las líneas que corrige.

    Es una versión sencilla del algoritmo SZZ. Se equivoca a veces: es una aproximación.
    """
    conocidos = {c['sha'] for c in cambios}
    origenes = []  # (fecha de la corrección, sha del cambio que introdujo el fallo)
    for c in cambios:
        if not c['arreglo']:
            continue
        padre = c['sha'] + '^'
        for _, borradas, ruta in c['archivos']:
            if not borradas or not h.es_produccion(ruta):
                continue
            diff = h.git(repo, 'diff', '-U0', '--no-renames', padre, c['sha'], '--', ruta)
            rangos = []
            for inicio, cuantas in TRAMO.findall(diff):
                n = int(cuantas) if cuantas else 1
                if n:
                    rangos += ['-L', f'{inicio},+{n}']
            if not rangos:
                continue
            culpa = h.git(repo, 'blame', '--first-parent', '-l', '-s', *rangos, padre, '--', ruta)
            for fila in culpa.splitlines():
                sha = fila.split()[0].lstrip('^')
                for completo in ([sha] if sha in conocidos else [s for s in conocidos if s.startswith(sha)]):
                    origenes.append((c['fecha'], completo))
    return origenes


def construir(cambios):
    estado, filas = {}, []
    for c in cambios:
        if h.toca_produccion(c):
            filas.append((c, h.variables(c, estado)))
        h.actualizar(estado, c)
    return filas


def captura_20(y, puntuacion):
    """De todos los cambios que dieron fallos, cuántos están en el 20 % que el modelo señala."""
    orden = np.argsort(-puntuacion, kind='stable')
    corte = max(1, int(round(len(y) * 0.2)))
    return y[orden[:corte]].sum() / max(1, y.sum())


def ajustar(tipo, x, y):
    escalador = StandardScaler().fit(x)
    if tipo == 'red':
        m = MLPClassifier(hidden_layer_sizes=(8,), activation='relu', solver='lbfgs',
                          alpha=1.0, max_iter=3000, random_state=0)
    else:
        m = LogisticRegression(max_iter=3000)
    m.fit(escalador.transform(x), y)
    return escalador, m


def exportar(tipo, escalador, m):
    if tipo == 'red':
        pesos = [w.tolist() for w in m.coefs_]
        sesgos = [b.tolist() for b in m.intercepts_]
    else:
        pesos = [[[w] for w in m.coef_[0].tolist()]]
        sesgos = [m.intercept_.tolist()]
    return {'tipo': tipo, 'variables': h.VARIABLES, 'media': escalador.mean_.tolist(),
            'escala': escalador.scale_.tolist(), 'pesos': pesos, 'sesgos': sesgos}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--rama', default='HEAD')
    ap.add_argument('--salida', default='riesgo-pr/modelo.json')
    ap.add_argument('--dias-espera', type=int, default=90,
                    help='los cambios más recientes aún no se sabe si fallarán: no se usan')
    args = ap.parse_args()
    warnings.filterwarnings('ignore')

    cambios = h.leer_cambios(args.repo, args.rama)
    if not cambios:
        sys.exit('El repositorio no tiene historial.')
    limite = cambios[-1]['fecha'] - args.dias_espera * 86400
    filas = [f for f in construir(cambios) if f[0]['fecha'] <= limite]
    origenes = origen_de_cada_arreglo(args.repo, cambios)

    x = np.array([f[1] for f in filas])
    fechas = np.array([f[0]['fecha'] for f in filas])
    todos = {sha for _, sha in origenes}
    y = np.array([int(f[0]['sha'] in todos) for f in filas])
    print(f'Cambios con código de producción: {len(y)}. Dieron lugar a una corrección: {int(y.sum())}.')
    if len(y) < 200 or y.sum() < 30:
        sys.exit('Historial insuficiente (hacen falta 200 cambios y 30 con correcciones). No se entrena.')

    # Se entrena con el pasado y se evalúa con lo posterior, como pasará en la realidad
    n = int(len(y) * 0.7)
    corte = fechas[n]
    sabido = {sha for fecha, sha in origenes if fecha < corte}
    y_pasado = np.array([int(f[0]['sha'] in sabido) for f in filas[:n]])
    x_futuro, y_futuro = x[n:], y[n:]
    if y_pasado.sum() < 10 or len(set(y_futuro)) < 2:
        sys.exit('No hay suficientes correcciones en los dos periodos para evaluar. No se entrena.')

    resultados = {}
    tamano = x_futuro[:, 0]
    resultados['solo tamaño'] = (roc_auc_score(y_futuro, tamano), captura_20(y_futuro, tamano))
    for tipo in ('logistica', 'red'):
        escalador, m = ajustar(tipo, x[:n], y_pasado)
        p = m.predict_proba(escalador.transform(x_futuro))[:, 1]
        resultados[tipo] = (roc_auc_score(y_futuro, p), captura_20(y_futuro, p))

    print('\nEvaluación sobre cambios posteriores a los de entrenamiento')
    print(f'{"método":<14}{"AUC":>6}{"fallos en el 20 % señalado":>30}')
    for nombre, (auc, cap) in resultados.items():
        print(f'{nombre:<14}{auc:6.2f}{cap:30.0%}')

    # La red solo se elige si gana con claridad: a igualdad, lo más simple
    tipo = 'red' if resultados['red'][0] > resultados['logistica'][0] + 0.01 else 'logistica'
    util = bool(resultados[tipo][0] >= resultados['solo tamaño'][0] + 0.03)

    escalador, m = ajustar(tipo, x, y)
    modelo = exportar(tipo, escalador, m)
    propias = np.array([h.probabilidad(modelo, fila) for fila in x])
    assert np.allclose(propias, m.predict_proba(escalador.transform(x))[:, 1], atol=1e-6)
    modelo.update(p50=float(np.percentile(propias, 50)), p80=float(np.percentile(propias, 80)), util=util,
                  evaluacion={k: {'auc': float(a), 'captura20': float(c)} for k, (a, c) in resultados.items()})
    with open(args.salida, 'w', encoding='utf-8') as f:
        json.dump(modelo, f, indent=1, ensure_ascii=False)

    print(f'\nElegido: {tipo}. Guardado en {args.salida}.')
    if not util:
        print('AVISO: no mejora de forma clara a ordenar por tamaño. No lo uséis todavía.')


if __name__ == '__main__':
    main()
