#!/usr/bin/env bash
# Despliega Pulso FV en el Docker Swarm del VPS iaGentek.
#   1) regenera semilla y entregables   2) sincroniza el código al VPS   3) migra Supabase maestría
#   4) construye las imágenes con el sha del commit   5) crea el secreto del DSN si falta
#   6) stack deploy + fuerza la imagen nueva   7) verifica especificación, contenedores y contenido servido
set -euo pipefail

# Datos del servidor: en deploy/.env.deploy (fuera del repositorio; plantilla en deploy/.env.deploy.ejemplo)
CONFIG="$(cd "$(dirname "$0")" && pwd)/.env.deploy"
[[ -f "$CONFIG" ]] || { echo "Falta deploy/.env.deploy (copia deploy/.env.deploy.ejemplo y llénalo)"; exit 1; }
set -a; source "$CONFIG"; set +a
: "${DOMINIO:?}" "${VPS:?}" "${PUERTO:?}" "${LLAVE:?}" "${DESTINO:?}" "${ARCHIVO_SECRETOS:?}" "${DB_SUPERUSUARIO:?}" "${DB_CONTENEDOR:?}"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
SSH=(ssh -p "$PUERTO" -i "$LLAVE" "$VPS")

cd "$RAIZ"
TAG="$(git rev-parse --short=12 HEAD 2>/dev/null || date +%Y%m%d%H%M%S)"
[[ -n "$(git status --porcelain -- backend frontend deploy db docs 2>/dev/null)" ]] && TAG="${TAG}-dirty"
echo "▶ Desplegando TAG=$TAG"
# Contenido académico (desde ../fuente) y catálogo de entregables con SHA-256
python3 scripts/generar_semilla.py
python3 scripts/preparar_entregables.py

rsync -az --delete -e "ssh -p $PUERTO -i $LLAVE" \
  --exclude .git --exclude '.venv*' --exclude node_modules --exclude dist --exclude .angular \
  --exclude .env.deploy --exclude __pycache__ --exclude .pytest_cache \
  ./ "$VPS:$DESTINO/src/"

"${SSH[@]}" bash -s -- "$TAG" "$DESTINO" "$DOMINIO" "$ARCHIVO_SECRETOS" "$DB_SUPERUSUARIO" "$DB_CONTENEDOR" <<'REMOTO'
set -euo pipefail
TAG="$1"; DESTINO="$2"; DOMINIO="$3"; ARCHIVO_SECRETOS="$4"; DB_SUPERUSUARIO="$5"; DB_CONTENEDOR="$6"
cd "$DESTINO/src"
# Contraseña del rol de la base: solo en el servidor. La primera vez se genera y se guarda con permisos 600.
if [[ ! -f "$ARCHIVO_SECRETOS" ]]; then
  umask 077; mkdir -p "$(dirname "$ARCHIVO_SECRETOS")"
  printf 'PULSOFV_DB_PASSWORD=%s\n' "$(openssl rand -hex 24)" > "$ARCHIVO_SECRETOS"
  echo "secreto local creado en $ARCHIVO_SECRETOS"
fi
source "$ARCHIVO_SECRETOS"

echo "── Migraciones (Supabase maestría)"
DB=$(docker ps -q --filter "name=$DB_CONTENEDOR" | head -1)
psql_() { docker exec -i "$DB" psql -v ON_ERROR_STOP=1 -q -U "$DB_SUPERUSUARIO" -d postgres "$@"; }
psql_ < db/migraciones/001_esquema.sql
psql_ < db/migraciones/003_contenido.sql
psql_ < db/catalogo_entregables.sql
# Siempre al final: reaplica RLS y revoca anon/authenticated en cualquier tabla nueva
estado_psql=0
psql_ -v app_password="'$PULSOFV_DB_PASSWORD'" < db/migraciones/002_seguridad.sql 2>&1 \
  | (grep -v NOTICE || true) || estado_psql=${PIPESTATUS[0]}
if (( estado_psql != 0 )); then
  exit "$estado_psql"
fi

echo "── Imágenes"
docker build -q -f backend/Dockerfile -t "pulsofv-backend:$TAG" -t pulsofv-backend:latest .
docker build -q -f frontend/Dockerfile -t "pulsofv-frontend:$TAG" -t pulsofv-frontend:latest .

if ! docker secret inspect pulsofv_db_dsn_v1 >/dev/null 2>&1; then
  printf 'postgresql://pulsofv_app:%s@supabase-maestria_db:5432/postgres' "$PULSOFV_DB_PASSWORD" \
    | docker secret create pulsofv_db_dsn_v1 - >/dev/null
  echo "secreto pulsofv_db_dsn_v1 creado"
fi

TAG="$TAG" DOMINIO="$DOMINIO" docker stack deploy -c deploy/stack.yml --resolve-image=never --detach=false pulsofv
# «converged» no garantiza la imagen nueva: se fuerza explícitamente
for s in api worker; do docker service update -q --detach=false --image "pulsofv-backend:$TAG" "pulsofv_$s" >/dev/null; done
docker service update -q --detach=false --image "pulsofv-frontend:$TAG" pulsofv_web >/dev/null

echo "── Especificación"
for s in api worker web redis; do
  printf '%-20s %s  %s\n' "pulsofv_$s" "$(docker service ls -f name=pulsofv_$s --format '{{.Replicas}}')" \
    "$(docker service inspect pulsofv_$s --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}' | cut -d@ -f1)"
done
echo "── Contenedores"
docker ps --filter name=pulsofv_ --format '{{.Names}}  {{.Status}}' | sed 's/\.[a-z0-9]\{25\}//'
echo "── Contenido servido"
curl --fail --retry 10 --retry-delay 3 --retry-all-errors -sS -o /dev/null -w "web  %{http_code}  %{content_type}\n" "https://$DOMINIO/"
curl --fail --retry 10 --retry-delay 3 --retry-all-errors -sS -w "\n" "https://$DOMINIO/api/health"
REMOTO
