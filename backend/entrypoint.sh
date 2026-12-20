#!/bin/sh
set -eu

echo "[entrypoint] Aplicando migraciones de Alembic..."
alembic upgrade head

if [ "${SEED_ON_STARTUP:-false}" = "true" ]; then
  echo "[entrypoint] Ejecutando seed idempotente de Apurímac..."
  python -m scripts.seed
fi

PORT_TO_BIND="${PORT:-8000}"
echo "[entrypoint] Iniciando Uvicorn en 0.0.0.0:${PORT_TO_BIND}..."
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port "${PORT_TO_BIND}" \
  --proxy-headers \
  --forwarded-allow-ips="*"
