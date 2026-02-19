#!/usr/bin/env bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

read -p "Удалить все данные БД (том pgdata)? [y/N] " -r
if [[ ! $REPLY =~ ^[yY]$ ]]; then
  echo "Отменено."
  exit 0
fi

docker compose down -v
echo "Контейнер и том pgdata удалены. При следующем запуске выполните: ./scripts/start-db.sh && alembic upgrade head"
