# REST API Справочника Организаций

REST API для справочника организаций с поддержкой зданий и древовидной структуры деятельностей. Реализовано на FastAPI и SQLAlchemy.

## Требования

- Docker и Docker Compose (рекомендуется)
- Или Python 3.11+ для локальной разработки

## Быстрый запуск с Docker

```bash
# Клонировать репозиторий
git clone <repo-url>
cd fintech-fastapi

# Создать файл .env (опционально, для кастомизации)
cp .env.example .env
# Отредактируйте .env при необходимости, особенно API_KEY

# Запустить все сервисы (БД и приложение)
docker compose up -d

# Приложение будет доступно по адресу http://localhost:8000
# Миграции применяются автоматически при запуске
```

Остановить все сервисы: `docker compose down`

Остановить с удалением данных: `docker compose down -v`

## Локальная разработка

```bash
# Создать виртуальное окружение
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Установить зависимости
pip install -e ".[dev]"

# Настроить переменные окружения
cp .env.example .env
# Отредактируйте .env при необходимости

# Запустить PostgreSQL в Docker
docker compose up -d db

# Применить миграции
alembic upgrade head

# Запустить сервер разработки
uvicorn app.main:app --reload
```

API доступен по адресу `http://127.0.0.1:8000`.

## Аутентификация

Все API endpoints требуют аутентификации через статический API ключ, передаваемый в HTTP заголовке `X-API-Key`.

По умолчанию используется ключ `default-api-key-change-in-production`. Для продакшена обязательно измените его в файле `.env` или через переменную окружения `API_KEY`.

## Документация API

После запуска сервера:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## API Endpoints

### Здания (Buildings)

- `GET /api/v1/buildings` - Список всех зданий

### Организации (Organizations)

- `GET /api/v1/organizations/{organization_id}` - Информация об организации по ID
- `GET /api/v1/organizations/by-building/{building_id}` - Список организаций в конкретном здании
- `GET /api/v1/organizations/by-activity/{activity_id}` - Список организаций по виду деятельности
- `GET /api/v1/organizations/by-radius?lat={lat}&lon={lon}&radius_km={radius}` - Поиск организаций в радиусе от точки
- `GET /api/v1/organizations/by-rectangle?lat={lat}&lon={lon}&width_km={width}&height_km={height}` - Поиск организаций в прямоугольной области
- `GET /api/v1/organizations/search-by-activity?activity_id={id}` - Поиск организаций по деятельности (с учетом вложенности)
- `GET /api/v1/organizations/search-by-name?name={name}` - Поиск организаций по названию

### Деятельности (Activities)

- `GET /api/v1/activities` - Список всех деятельностей в древовидной структуре

## Примеры использования

### Получить список всех зданий

```bash
curl -X GET "http://localhost:8000/api/v1/buildings" \
  -H "X-API-Key: default-api-key-change-in-production"
```

### Получить организацию по ID

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/1" \
  -H "X-API-Key: default-api-key-change-in-production"
```

### Поиск организаций в радиусе

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/by-radius?lat=55.7558&lon=37.6173&radius_km=5" \
  -H "X-API-Key: default-api-key-change-in-production"
```

### Поиск организаций в прямоугольной области

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/by-rectangle?lat=55.7558&lon=37.6173&width_km=10&height_km=10" \
  -H "X-API-Key: default-api-key-change-in-production"
```

### Поиск организаций по деятельности (с учетом вложенности)

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/search-by-activity?activity_id=1" \
  -H "X-API-Key: default-api-key-change-in-production"
```

### Поиск организаций по названию

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/search-by-name?name=Рога" \
  -H "X-API-Key: default-api-key-change-in-production"
```

### Получить список деятельностей (древовидная структура)

```bash
curl -X GET "http://localhost:8000/api/v1/activities" \
  -H "X-API-Key: default-api-key-change-in-production"
```

## Структура данных

### Организация
- Название
- Одно здание (обязательно)
- Несколько видов деятельности (many-to-many)
- Несколько номеров телефонов

### Здание
- Адрес
- Географические координаты (широта, долгота)

### Деятельность
- Название
- Древовидная структура (parent-child)
- Максимум 3 уровня вложенности

## Структура проекта

| Директория / файл | Назначение |
|-------------------|------------|
| `app/` | Код приложения |
| `app/main.py` | Точка входа FastAPI, CORS, lifespan |
| `app/config.py` | Настройки из переменных окружения |
| `app/database.py` | Подключение к БД, сессия, `Base` |
| `app/api/` | Роутеры и зависимости (deps) |
| `app/api/v1/` | API версии 1, префикс `/api/v1` |
| `app/api/v1/endpoints/` | Endpoints: buildings, organizations, activities |
| `app/models/` | Модели SQLAlchemy (ORM): Building, Organization, Activity, PhoneNumber |
| `app/schemas/` | Схемы Pydantic (запросы/ответы) |
| `app/services/` | Бизнес-логика: геопространственные функции, работа с деревом деятельностей |
| `tests/` | Тесты (pytest) |
| `alembic/` | Миграции БД |
| `scripts/` | Скрипты БД: `start-db.sh`, `stop-db.sh`, `clean-pgdata.sh` |
| `docker-compose.yml` | Конфигурация Docker Compose (БД и приложение) |
| `Dockerfile` | Docker образ приложения |

## Переменные окружения

Основные переменные окружения (можно задать в `.env` или через Docker Compose):

- `DATABASE_URL` - URL подключения к PostgreSQL
- `API_KEY` - Статический API ключ для аутентификации (обязательно изменить в продакшене!)
- `DEBUG` - Режим отладки (true/false)
- `PROJECT_NAME` - Название проекта

## Тесты

```bash
pytest
```

Для тестов используется та же `DATABASE_URL`; при необходимости задайте отдельную тестовую БД (например, `fintech_test`) в `.env`.

## Развертывание в продакшене

1. Измените `API_KEY` в `.env` на безопасный ключ
2. Настройте `DATABASE_URL` для вашей БД
3. Установите `DEBUG=false`
4. Запустите через Docker Compose: `docker compose up -d`