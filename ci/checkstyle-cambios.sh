#!/usr/bin/env bash
# Aplica las reglas de nomenclatura solo a los archivos Java que cambia la PR,
# para que el código antiguo no bloquee a nadie. Proyecto Maven de un solo módulo.
set -euo pipefail
BASE="${BASE:-origin/main}"

cambiados=$(git diff --name-only --diff-filter=AMR "$BASE...HEAD" -- ':(glob)src/main/java/**/*.java' \
  | sed 's#^src/main/java/##' | paste -sd, -)

if [ -z "$cambiados" ]; then
  echo "No hay Java de producción cambiado."
  exit 0
fi

mvn -B org.apache.maven.plugins:maven-checkstyle-plugin:3.6.0:check \
  -Dcheckstyle.config.location="$PWD/ci/checkstyle.xml" \
  -Dcheckstyle.consoleOutput=true \
  -Dcheckstyle.includes="$cambiados"
