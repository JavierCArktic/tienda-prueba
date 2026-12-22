#!/usr/bin/env bash
# Protege main en GitHub. Requiere `gh` con sesión de administrador del repositorio.
#
#   scripts/proteger-rama.sh propietario/repo [controles] [aprobaciones]
#
# Ejemplos:
#   scripts/proteger-rama.sh yo/tienda                                  # prueba en solitario
#   scripts/proteger-rama.sh empresa/repo reglas,build,secretos,sonar 1 # equipo
set -euo pipefail

REPO="${1:?Uso: $0 propietario/repo [controles] [aprobaciones]}"
CONTROLES="${2:-reglas,build,secretos}"
APROBACIONES="${3:-0}" # en solitario 0: GitHub no deja aprobar tu propia PR

lista=$(printf '"%s",' ${CONTROLES//,/ })
PROPIETARIOS=false
if [ "$APROBACIONES" -gt 0 ]; then PROPIETARIOS=true; fi

gh api -X PUT "repos/$REPO/branches/main/protection" --input - >/dev/null <<JSON
{
  "required_status_checks": { "strict": true, "contexts": [${lista%,}] },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": $APROBACIONES,
    "require_code_owner_reviews": $PROPIETARIOS
  },
  "restrictions": null
}
JSON
echo "main protegida en $REPO. Controles obligatorios: $CONTROLES. Aprobaciones: $APROBACIONES."
