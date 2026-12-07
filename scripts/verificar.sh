#!/usr/bin/env bash
# Verificación local de Pulso FV con los MISMOS pasos que el CI (.github/workflows/ci.yml): un solo comando.
#   bash scripts/verificar.sh            lint, pytest, tipos, build, estilo, pruebas frontend, SQL, bash -n y menciones
#   bash scripts/verificar.sh --e2e      además, el recorrido con navegador sin ventana contra scripts/servidor_local.py
# Al final imprime una tabla con cada paso en OK o FALLA y sale con el número de fallas (0 = todo en verde).
# Lo que no se corre aquí (escaneo de secretos del historial, auditoría de dependencias, imágenes) lo hace el CI.
set -uo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ" || exit 2
E2E=0
for a in "$@"; do
  case "$a" in
    --e2e) E2E=1 ;;
    *) echo "opción desconocida: $a (usa --e2e)"; exit 2 ;;
  esac
done

PY="$RAIZ/backend/.venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"
LOG="$(mktemp -t verificar.XXXXXX)"
trap 'rm -f "$LOG"' EXIT
NOMBRES=()
ESTADOS=()

paso() {
  local nombre="$1"; shift
  printf '\n> %s\n' "$nombre"
  if ( "$@" ) >"$LOG" 2>&1; then
    ESTADOS+=("OK")
    case "$nombre" in
      "backend - pytest"|e2e*) tail -2 "$LOG" ;;
    esac
  else
    ESTADOS+=("FALLA")
    tail -40 "$LOG"
  fi
  NOMBRES+=("$nombre")
}

sintaxis_bash() {
  local f fallo=0
  while IFS= read -r f; do
    bash -n "$f" || { echo "error de sintaxis en $f"; fallo=1; }
  done < <(git ls-files --cached --others --exclude-standard '*.sh' '.githooks/*')
  return "$fallo"
}

pytest_backend() { cd backend && "$PY" -m pytest -q; }
paso "backend - lint de Python" "$PY" -m ruff check --no-cache --select E9,F63,F7,F82 backend/app scripts
paso "backend - pytest" pytest_backend
if [ ! -d frontend/node_modules ]; then
  paso "frontend - dependencias (npm ci)" bash -c "cd frontend && npm ci --no-audit --no-fund"
fi
paso "frontend - tipos y plantillas Angular" bash -c "cd frontend && npm run tipos"
paso "frontend - ng build (producción)" bash -c "cd frontend && npx ng build"
paso "frontend - guardián de estilo global" bash -c "cd frontend && node herramientas/revisa-estilo-global.mjs"
paso "frontend - pruebas de node (reintentos)" bash -c "cd frontend && npm test"
paso "base - migraciones y permisos en PostgreSQL desechable" node scripts/verificar-postgres.mjs
paso "scripts - bash -n de los .sh y los ganchos" sintaxis_bash
paso "repositorio - menciones prohibidas (git ls-files)" bash scripts/menciones_prohibidas.sh
if [ "$E2E" -eq 1 ]; then
  paso "e2e - recorrido con navegador sin ventana" node scripts/e2e.mjs
else
  NOMBRES+=("e2e - recorrido con navegador (corre con --e2e)")
  ESTADOS+=("OMITIDO")
fi

printf '\n%-60s %s\n' "PASO" "RESULTADO"
printf '%-60s %s\n' "------------------------------------------------------------" "---------"
fallas=0
for i in "${!NOMBRES[@]}"; do
  printf '%-60s %s\n' "${NOMBRES[$i]}" "${ESTADOS[$i]}"
  [ "${ESTADOS[$i]}" = "FALLA" ] && fallas=$((fallas + 1))
done
if [ "$fallas" -eq 0 ]; then echo "TODO EN VERDE"; else echo "$fallas paso(s) con FALLA"; fi
exit "$fallas"
