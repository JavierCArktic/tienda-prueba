"""Lee el historial de Git y calcula, para cada cambio, las variables que usa el modelo.

No usa quién hizo el cambio: el modelo puntúa cambios, no personas.
Solo usa la biblioteca estándar de Python.
"""
import math
import re
import subprocess

ARREGLO = re.compile(r'\b(fix\w*|bug\w*|hotfix|defect\w*|arregl\w*|corrig\w*|correcci[oó]n)\b', re.IGNORECASE)

VARIABLES = [
    'tamano', 'parte_borrada', 'archivos', 'carpetas', 'reparto',
    'toca_tests', 'es_arreglo', 'cambios_previos', 'arreglos_previos', 'dias_sin_tocar',
]

NOMBRES = {
    'tamano': 'tamaño del cambio',
    'parte_borrada': 'mucho código borrado o modificado',
    'archivos': 'número de archivos',
    'carpetas': 'número de carpetas',
    'reparto': 'cambio repartido entre muchos archivos',
    'toca_tests': 'tests tocados',
    'es_arreglo': 'es una corrección',
    'cambios_previos': 'archivos que cambian a menudo',
    'arreglos_previos': 'archivos con correcciones anteriores',
    'dias_sin_tocar': 'tiempo sin tocar esos archivos',
}


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, '-c', 'core.quotepath=off', *args], check=True,
                          capture_output=True, encoding='utf-8', errors='replace').stdout


def es_produccion(ruta):
    return ruta.endswith('.java') and 'src/test/' not in ruta


def leer_numstat(texto):
    archivos = []
    for fila in texto.splitlines():
        partes = fila.split('\t')
        if len(partes) == 3:
            nuevas, borradas, ruta = partes
            archivos.append((int(nuevas) if nuevas.isdigit() else 0,
                             int(borradas) if borradas.isdigit() else 0, ruta))
    return archivos


def leer_cambios(repo, ref='HEAD'):
    """Un elemento por commit (o merge de PR) de la rama principal, del más antiguo al más nuevo."""
    salida = git(repo, 'log', '--first-parent', '--reverse', '--diff-merges=first-parent',
                 '--numstat', '--no-renames', '--format=%x01%H%x02%ct%x02%B%x03', ref)
    cambios = []
    for bloque in salida.split('\x01')[1:]:
        cabecera, _, numstat = bloque.partition('\x03')
        sha, fecha, mensaje = cabecera.split('\x02', 2)
        cambios.append({'sha': sha, 'fecha': int(fecha), 'mensaje': mensaje,
                        'arreglo': bool(ARREGLO.search(mensaje)), 'archivos': leer_numstat(numstat)})
    return cambios


def variables(cambio, estado):
    """Variables de un cambio usando solo lo que se sabía antes de él."""
    archivos = cambio['archivos']
    nuevas = sum(a[0] for a in archivos)
    borradas = sum(a[1] for a in archivos)
    total = nuevas + borradas
    reparto = 0.0
    if len(archivos) > 1 and total:
        partes = [(a[0] + a[1]) / total for a in archivos if a[0] + a[1]]
        reparto = -sum(p * math.log2(p) for p in partes) / math.log2(len(archivos))
    previos = [estado.get(a[2], (0, 0, cambio['fecha'])) for a in archivos if es_produccion(a[2])]
    cuantos = len(previos) or 1
    return [
        math.log1p(total),
        borradas / total if total else 0.0,
        math.log1p(len(archivos)),
        math.log1p(len({a[2].rpartition('/')[0] for a in archivos})),
        reparto,
        float(any('src/test/' in a[2] for a in archivos)),
        float(cambio['arreglo']),
        math.log1p(sum(p[0] for p in previos) / cuantos),
        math.log1p(sum(p[1] for p in previos)),
        math.log1p(sum(max(0, cambio['fecha'] - p[2]) for p in previos) / cuantos / 86400),
    ]


def actualizar(estado, cambio):
    for _, _, ruta in cambio['archivos']:
        veces, arreglos, _ = estado.get(ruta, (0, 0, 0))
        estado[ruta] = (veces + 1, arreglos + int(cambio['arreglo']), cambio['fecha'])


def toca_produccion(cambio):
    return any(es_produccion(a[2]) for a in cambio['archivos'])


def probabilidad(modelo, x):
    """El paso hacia delante de la red, a mano: las mismas cuentas que explica la guía."""
    v = [(xi - m) / e for xi, m, e in zip(x, modelo['media'], modelo['escala'])]
    for capa, (pesos, sesgos) in enumerate(zip(modelo['pesos'], modelo['sesgos'])):
        v = [sum(v[i] * pesos[i][j] for i in range(len(v))) + sesgos[j] for j in range(len(sesgos))]
        if capa < len(modelo['pesos']) - 1:
            v = [max(0.0, z) for z in v]  # ReLU
    return 1 / (1 + math.exp(-max(-60.0, min(60.0, v[0]))))  # sigmoide
