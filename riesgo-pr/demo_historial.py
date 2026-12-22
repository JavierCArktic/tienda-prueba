"""Crea un repositorio de mentira para probar el modelo sin datos reales.

Uso:  python riesgo-pr/demo_historial.py /tmp/demo
Las cifras que salgan con él NO dicen nada sobre tu proyecto: los fallos están inventados.
"""
import math
import os
import random
import subprocess
import sys
import time

DIA = 86400


def main(destino, cambios=900, semilla=7):
    azar = random.Random(semilla)
    os.makedirs(destino, exist_ok=False)
    base = os.path.join(destino, 'src/main/java/demo')
    os.makedirs(base)

    def git(*a, fecha=None):
        entorno = dict(os.environ)
        if fecha:
            entorno.update(GIT_AUTHOR_DATE=f'{fecha} +0000', GIT_COMMITTER_DATE=f'{fecha} +0000')
        subprocess.run(['git', '-C', destino, *a], check=True, capture_output=True, env=entorno)

    git('init', '-b', 'main')
    git('config', 'user.name', 'demo')
    git('config', 'user.email', 'demo@example.invalid')

    archivos = {f'Clase{i}.java': [f'int v{i}_{j} = {j};' for j in range(40)] for i in range(40)}
    peso = [1 / (i + 1) ** 0.8 for i in range(40)]  # unos pocos archivos cambian mucho
    contador = 0
    pendientes = []  # (fecha en la que se descubre, archivo, línea con fallo)

    def escribir(nombre):
        with open(os.path.join(base, nombre), 'w') as f:
            f.write('\n'.join(archivos[nombre]) + '\n')

    fecha = int(time.time()) - int(cambios * 0.9 * DIA)  # el historial acaba hoy
    for nombre in archivos:
        escribir(nombre)
    git('add', '-A')
    git('commit', '-m', 'inicio', fecha=fecha)

    for n in range(cambios):
        fecha += int(azar.uniform(0.3, 1.5) * DIA)
        vencidos = [p for p in pendientes if p[0] <= fecha]
        if vencidos:
            _, nombre, linea = vencidos[0]
            pendientes.remove(vencidos[0])
            if linea in archivos[nombre]:
                i = archivos[nombre].index(linea)
                contador += 1
                archivos[nombre][i] = f'int ok{contador} = 0;'
                escribir(nombre)
                git('add', '-A')
                git('commit', '-m', f'fix: corrige un fallo en {nombre}', fecha=fecha)
                continue
        cuantos = min(12, 1 + int(azar.expovariate(0.7)))
        elegidos = set(azar.choices(list(archivos), weights=peso, k=cuantos))
        tamano = 0
        nuevas = []
        for nombre in sorted(elegidos):
            for _ in range(1 + int(azar.expovariate(1 / 8))):
                contador += 1
                linea = f'int n{contador} = {n};'
                pos = azar.randrange(len(archivos[nombre]))
                if azar.random() < 0.3:
                    archivos[nombre][pos] = linea
                else:
                    archivos[nombre].insert(pos, linea)
                nuevas.append((nombre, linea))
                tamano += 1
            escribir(nombre)
        calor = sum(peso[int(x[5:-5])] for x in elegidos) / len(elegidos)
        riesgo = 1 / (1 + math.exp(-(-4.2 + 0.7 * math.log1p(tamano) + 2.5 * calor + 0.25 * len(elegidos))))
        if azar.random() < riesgo:
            nombre, linea = azar.choice(nuevas)
            pendientes.append((fecha + int(azar.uniform(2, 60) * DIA), nombre, linea))
        git('add', '-A')
        git('commit', '-m', f'feat: cambio {n}', fecha=fecha)

    print(f'Repositorio de prueba creado en {destino}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'demo-historial')
