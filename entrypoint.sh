#!/usr/bin/env bash
set -e

# ждем, пока БД поднимется
echo "Waiting for Postgres at db:5432..."
until nc -z db 5432; do
  sleep 0.5
done
echo "Postgres is up."

# накатываем миграции
alembic upgrade head

# стартуем сервер
exec uvicorn main:app --host 0.0.0.0 --port ${PORT}
