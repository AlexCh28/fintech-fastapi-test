# Fintech REST API

REST API на FastAPI и SQLAlchemy.

## Требования

- Python 3.11+
- Docker и Docker Compose (для запуска PostgreSQL)

## Установка

```bash
git clone <repo-url>
cd fintech-fastapi
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
# При необходимости отредактируйте .env (DATABASE_URL должен совпадать с docker-compose)
```

## Запуск

```bash
# Запустить PostgreSQL в Docker
./scripts/start-db.sh
# или: docker compose up -d db

# Подождать пару секунд, затем применить миграции
alembic upgrade head

# Запуск сервера
uvicorn app.main:app --reload
```

Остановить БД: `./scripts/stop-db.sh` (или `docker compose down`).

Полная очистка данных БД (удаление тома pgdata): `./scripts/clean-pgdata.sh`. После этого при следующем запуске снова выполните `alembic upgrade head`.

API доступен по адресу `http://127.0.0.1:8000`.

## Документация API

После запуска сервера:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Структура проекта

| Директория / файл | Назначение |
|-------------------|------------|
| `app/` | Код приложения |
| `app/main.py` | Точка входа FastAPI, CORS, lifespan |
| `app/config.py` | Настройки из переменных окружения |
| `app/database.py` | Подключение к БД, сессия, `Base` |
| `app/api/` | Роутеры и зависимости (deps) |
| `app/api/v1/` | API версии 1, префикс `/api/v1` |
| `app/models/` | Модели SQLAlchemy (ORM) |
| `app/schemas/` | Схемы Pydantic (запросы/ответы) |
| `app/services/` | Бизнес-логика (по необходимости) |
| `tests/` | Тесты (pytest) |
| `alembic/` | Миграции БД |
| `scripts/` | Скрипты БД: `start-db.sh`, `stop-db.sh`, `clean-pgdata.sh` |
| `docker-compose.yml` | Конфигурация PostgreSQL в Docker |

## Тесты

```bash
pytest
```

Для тестов используется та же `DATABASE_URL`; при необходимости задайте отдельную тестовую БД (например, `fintech_test`) в `.env` или при запуске: `DATABASE_URL=... pytest`.

## Лицензия

По желанию.
