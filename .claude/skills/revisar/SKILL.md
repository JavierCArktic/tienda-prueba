---
name: revisar
description: Revisión completa de los cambios actuales desde cuatro puntos de vista (arquitectura, nombres, tests y seguridad). Usar antes de un commit o de abrir una pull request.
---

Actúa como coordinador. Si la persona indica una rama base, compárate con ella.

1. Obtén el cambio con `git diff HEAD` y `git status --porcelain` (para los archivos nuevos). Con rama base, usa `git diff <base>...HEAD`. Si no hay cambios, dilo y termina.
2. Ejecuta la build con tests (`mvn -q verify`). Si falla, muestra el error y termina: primero tiene que pasar lo objetivo. Si no puedes ejecutarla, dilo en el veredicto.
3. Lee las reglas de `AGENTS.md` y las instrucciones de cada revisor:
   `.claude/agents/revisor-arquitectura.md`, `revisor-nomenclatura.md`, `revisor-tests.md` y `revisor-seguridad.md`.
4. Si tu herramienta permite subagentes, lanza los cuatro en paralelo, cada uno con su archivo de instrucciones, la lista de archivos y el diff. Si no, haz las cuatro revisiones una detrás de otra, sin mezclar sus puntos de vista.
5. Une los resultados: elimina duplicados, verifica en el código cada hallazgo bloqueante y descarta los que no se sostengan.
6. Entrega una tabla (gravedad, archivo:línea, problema, propuesta) y un veredicto: listo, listo con cambios menores o no listo.

No modifiques código ni hagas commit: decide la persona.
