# Kit: controles de pull request para backend Java

Un proyecto de ejemplo muy pequeño y las piezas para copiar a un proyecto real.
La explicación de cada archivo y el paso a paso completo están en la guía; aquí van los comandos.

## Reglas antes de empezar

- No pongas código ni datos de la empresa en una cuenta personal (Claude, Copilot, GitHub o SonarQube).
  En el Espacio Económico Europeo y Suiza, las condiciones de las cuentas personales de Claude no permiten
  el uso comercial o de negocio: el permiso de un jefe no lo cambia.
- El repositorio de prueba es público y con datos inventados: nada de nombres ni direcciones de la empresa.
- No instales Claude Code en el equipo corporativo. La prueba inicial no usa ninguna IA.

## Qué hay

| Carpeta o archivo | Para qué | ¿Se usa en la prueba inicial? |
| --- | --- | --- |
| `.github/workflows/pr.yml` | Los tres controles que bloquean: reglas, build y secretos | Sí |
| `ci/` | Scripts y normas de esos controles | Sí |
| `src/`, `pom.xml` | Proyecto Java 21 de ejemplo, con ArchUnit y JaCoCo | Sí |
| `scripts/` | Pruebas progresivas y protección de la rama | Sí |
| `.devcontainer/` | Entorno Java 21 para GitHub Codespaces | Opcional |
| `AGENTS.md`, `CLAUDE.md`, `.claude/` | Reglas y revisores para la IA del IDE | No: necesita licencia de empresa |
| `workflows-opcionales/` | SonarQube, Fortify, riesgo y revisión con IA | No |
| `riesgo-pr/` | Modelo que estima el riesgo de una PR | No |
| `redes-neuronales/` | Ejemplos para aprender | No |

Solo está activo lo que hay en `.github/workflows/`. Para activar un opcional se copia ahí.

## Fase 0: prueba sin IA, sin instalar nada

Hace falta una cuenta de GitHub (personal, o un repositorio de pruebas que te dé la empresa).

1. Crea un repositorio público `tienda-prueba` marcando "Add a README file".
2. En el repositorio: **Code > Codespaces > Create codespace on main**.
3. Arrastra `kit-pr-ia.zip` al explorador de archivos y ejecuta en el terminal:

   ```bash
   unzip kit-pr-ia.zip && cp -a kit-pr-ia/. . && rm -rf kit-pr-ia kit-pr-ia.zip
   git add -A && git commit -m "TIE-1 proyecto de prueba" && git push
   ```

   Si el `push` se rechaza y menciona `workflow` (sin probar):
   `unset GITHUB_TOKEN && gh auth login -h github.com -p https -w -s workflow && gh auth setup-git && git push`

4. `bash scripts/pruebas.sh 1` y espera a ver `reglas`, `build` y `secretos` en verde en la PR.
5. Protege `main`: **Settings > Branches > Add classic branch protection rule**:
   - Branch name pattern: `main`
   - "Require a pull request before merging", **sin** "Require approvals"
   - "Require status checks to pass before merging": añade `reglas`, `build` y `secretos`
     (solo aparecen después de haberse ejecutado una vez)
   - "Do not allow bypassing the above settings"
6. Integra la PR de la prueba 1 y sigue en orden:

| Comando | Qué cambia | Qué debe pasar |
| --- | --- | --- |
| `bash scripts/pruebas.sh 2` | Título sin ticket | `reglas` rojo |
| `bash scripts/pruebas.sh 3` | Código sin test | `reglas` y `build` rojo |
| `bash scripts/pruebas.sh 4` | Método mal nombrado | `build` rojo (Checkstyle) |
| `bash scripts/pruebas.sh 5` | Controlador que usa el repositorio | `build` rojo (ArchUnit) |
| `bash scripts/pruebas.sh 6` | Clave escrita en un archivo | `secretos` rojo |
| `bash scripts/pruebas.sh 7` | PR de 700 líneas | `reglas` rojo |
| `bash scripts/pruebas.sh 8` | Subir directo a `main` | GitHub lo rechaza |

`CODEOWNERS` se deja como está: no actúa hasta que la rama exija aprobaciones (Fase 1).

Para hacerlo en tu equipo en lugar de Codespaces: Git, [GitHub CLI](https://cli.github.com) y
`bash scripts/proteger-rama.sh TU-USUARIO/tienda-prueba` para el paso 5. En Windows, usa Git Bash.
Java 21 y Maven solo hacen falta si quieres compilar tú (`mvn -B verify`); Node, solo para `ci/*.mjs`.

## IA en el IDE (solo con licencia de empresa)

Sin instalar Claude Code, hay dos caminos en IntelliJ, según lo que tenga o contrate la empresa:

- **GitHub Copilot** eligiendo un modelo Claude. Lee `AGENTS.md` y las skills de `.claude/skills/`
  (en JetBrains, en versión preliminar). No ejecuta el hook.
- **JetBrains AI**, agente "Claude Agent". Lee `CLAUDE.md`, que remite a `AGENTS.md`.
  Las skills se llaman escribiendo `$revisar`.

`.claude/settings.json` y `.claude/hooks/` están pensados para Claude Code. No cuentes con que bloqueen la
lectura de secretos en otra herramienta: no tengas claves reales en la carpeta del proyecto.

## Fase 1: repositorio de la empresa, sin IA

1. Consigue permiso, un repositorio piloto y alguien con permisos de administrador.
2. Copia `ci/`, `.github/workflows/pr.yml` y `CODEOWNERS` (cambia `@TU-USUARIO-O-EQUIPO` por el equipo
   que mantiene los controles). Añade al `pom.xml` los plugins y la dependencia de ArchUnit.
3. Copia `ArquitecturaTest.java` y cambia el paquete. Con código antiguo, usa `FreezingArchRule`.
4. Déjalo dos semanas sin marcar como obligatorio. Ajusta umbrales.
5. Protege la rama: `bash scripts/proteger-rama.sh empresa/repo reglas,build,secretos 1`.
   Sustituye la protección que ya exista: míralo antes con quien administre el repositorio.
6. SonarQube y Fortify: copia su workflow de `workflows-opcionales/` y configura secretos y variables.
   - Si los servidores son internos, hace falta un runner propio (`runs-on: self-hosted`).
   - SonarQube Server necesita edición Developer o superior para analizar PR.
7. Modelo de riesgo, en un equipo de la empresa y sin enviar nada fuera:
   `python riesgo-pr/entrenar.py --repo /ruta/al/repo --salida riesgo-pr/modelo.json`
   Si no sale el aviso de que no aporta, súbelo por PR junto con `riesgo-pr.yml`.

## Fase 2: revisión con IA en la PR

Con una clave de API de la empresa y límite de gasto: copia `workflows-opcionales/revision-ia.yml` a
`.github/workflows/` y crea el secreto `ANTHROPIC_API_KEY`. Instala Claude Code en la máquina temporal
de GitHub, no en ningún equipo.

## Ajustes

`PATRON_TITULO`, `MAX_LINEAS` y `PERMITIR_SIN_TESTS` en el control `reglas`. `IA_BLOQUEA=true` hace fallar
el control de IA ante un hallazgo bloqueante.

Quien pueda escribir en el repositorio puede cambiar los workflows y leer sus secretos. No uses `pull_request_target`.

## Qué está probado

"En local" significa en una máquina Linux con un remoto de Git y `gh` simulados, sin Maven: JUnit 5.10,
Checkstyle 8.36, JaCoCo 0.8.11 y Gitleaks 8.16 del sistema, no las versiones del pipeline.

| Pieza | Estado |
| --- | --- |
| Código Java y tests JUnit | Compilados y ejecutados en local (6 tests en verde) |
| Pruebas 1, 2, 3, 4, 6, 7 y 8, y arreglar la 2 y la 3 | El control esperado falla o pasa, en local |
| Prueba 5 y `ArquitecturaTest` (ArchUnit) | **Sin compilar ni ejecutar** |
| `pom.xml` (Maven) | **Sin ejecutar** |
| Workflows de GitHub y GitLab, `.devcontainer`, Codespaces | Formato validado; **sin ejecutar** |
| `proteger-rama.sh` y la protección desde la web | **Sin ejecutar** contra GitHub |
| `revision-ia.mjs` | Probado con un sustituto de `claude`; **sin llamar al modelo** |
| Modelo de riesgo | Ejecutado con un historial inventado |
| Skills y revisores en Copilot, JetBrains o Claude Code | **Sin ejecutar** |
| SonarQube, Fortify y su MCP | **Sin ejecutar**: hacen falta cuentas |
| `UnaNeurona.java`, `RedXor.java` | Ejecutados |
| `PredecirOnnx.java` | **Sin compilar** |
