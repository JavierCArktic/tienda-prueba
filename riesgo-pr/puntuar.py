"""Puntúa el riesgo de una pull request. Solo informa: no bloquea.

Lee el modelo desde la rama base, para que una PR no pueda cambiar cómo se la puntúa.
"""
import json
import os
import subprocess

import historial as h


def main():
    base = os.environ.get('BASE', 'origin/main')
    try:
        modelo = json.loads(h.git('.', 'show', f'{base}:riesgo-pr/modelo.json'))
    except subprocess.CalledProcessError:
        print('La rama base no tiene riesgo-pr/modelo.json: se omite.')
        return
    if not modelo.get('util'):
        print('El modelo no supera a la regla de tamaño: no se publica puntuación.')
        return

    estado = {}
    for cambio in h.leer_cambios('.', base):
        h.actualizar(estado, cambio)

    archivos = h.leer_numstat(h.git('.', 'diff', '--numstat', '--no-renames', f'{base}...HEAD'))
    pr = {'archivos': archivos, 'fecha': int(h.git('.', 'log', '-1', '--format=%ct', 'HEAD')),
          'arreglo': bool(h.ARREGLO.search(os.environ.get('TITULO', '')))}
    if not h.toca_produccion(pr):
        print('La PR no cambia código de producción.')
        return

    x = h.variables(pr, estado)
    p = h.probabilidad(modelo, x)
    nivel = 'alto' if p >= modelo['p80'] else 'medio' if p >= modelo['p50'] else 'bajo'

    # Cuánto bajaría la puntuación si cada variable fuese la habitual
    efectos = []
    for i, nombre in enumerate(h.VARIABLES):
        habitual = x[:i] + [modelo['media'][i]] + x[i + 1:]
        efecto = p - h.probabilidad(modelo, habitual)
        if efecto > 0.01 and x[i] > modelo['media'][i]:  # solo lo que está por encima de lo habitual
            efectos.append((efecto, h.NOMBRES[nombre]))
    causas = [n for _, n in sorted(efectos, reverse=True)[:3]]

    informe = [f'## Riesgo estimado de la PR: {nivel}', '',
               'Comparado con los cambios anteriores de este repositorio. Es orientativo.']
    if causas and nivel != 'bajo':
        informe += ['', 'Lo que más lo sube: ' + ', '.join(causas) + '.']
    texto = '\n'.join(informe) + '\n'
    with open('informe-riesgo.md', 'w', encoding='utf-8') as f:
        f.write(texto)
    print(texto)


if __name__ == '__main__':
    main()
