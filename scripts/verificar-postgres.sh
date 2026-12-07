#!/usr/bin/env bash
# Mismo ensayo que verificar-postgres.mjs sobre la versión de servidor de producción.
set -euo pipefail
cd "$(dirname "$0")/.."
contenedor="$(docker run -d --rm -e POSTGRES_HOST_AUTH_METHOD=trust postgres:15)"
trap 'docker stop "$contenedor" >/dev/null' EXIT
listo=0
for ((i=0; i<30; i++)); do
  if docker exec "$contenedor" pg_isready -h 127.0.0.1 -U postgres -q; then listo=1; break; fi
  sleep 1
done
[[ "$listo" -eq 1 ]] || { echo "PostgreSQL no arrancó"; exit 1; }

pg=(docker exec -i "$contenedor" psql -Xq -v ON_ERROR_STOP=1 -U postgres)
"${pg[@]}" < scripts/sql/preparar-postgres.sql
"${pg[@]}" < db/migraciones/001_esquema.sql
"${pg[@]}" < scripts/sql/verificar-esquema.sql
for pasada in 1 2; do
  "${pg[@]}" < db/migraciones/001_esquema.sql
  "${pg[@]}" < db/migraciones/003_contenido.sql
  "${pg[@]}" < db/catalogo_entregables.sql
  "${pg[@]}" -v "app_password='prueba'" < db/migraciones/002_seguridad.sql
  "${pg[@]}" < scripts/sql/verificar-permisos.sql
done
echo "PostgreSQL 15: RLS, permisos y migraciones en verde"
