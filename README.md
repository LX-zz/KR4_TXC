# Контрольная работа №4

FastAPI-проект для заданий 9.1, 10.1, 10.2, 11.1 и 11.2.

## Что реализовано

- Alembic настроен для SQLite.
- Есть модель SQLAlchemy `Product` с полями `id`, `title`, `price`, `count`, `description`.
- Есть две миграции: создание таблицы `products` и добавление `description NOT NULL`.
- Есть seed-скрипт для добавления двух товаров.
- Реализованы пользовательские исключения `CustomExceptionA` и `CustomExceptionB`.
- Реализован кастомный обработчик ошибок валидации FastAPI/Pydantic.
- Есть CRUD-эндпоинты для пользователей в in-memory словаре.
- Добавлены обычные pytest-тесты и асинхронные тесты через `pytest-asyncio`, `httpx.AsyncClient`, `ASGITransport` и `Faker`.

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

При необходимости можно скопировать пример переменных окружения:

```bash
cp .env.example .env
```

## Миграции и проверка задания 9.1

Полный сценарий с добавлением двух записей после первой миграции:

```bash
rm -f app.db
alembic upgrade 0001_initial_products
python -m app.seed_products
python -m app.check_products

alembic upgrade head
python -m app.check_products
```

В выводе после второй миграции у таблицы `products` должен появиться столбец `description`.

Если нужно просто поднять актуальную схему:

```bash
alembic upgrade head
python -m app.seed_products
python -m app.check_products
```

## Запуск приложения

```bash
uvicorn app.main:app --reload
```

После запуска:

- Swagger UI: <http://127.0.0.1:8000/docs>
- Healthcheck: <http://127.0.0.1:8000/health>

## Примеры проверки API

Создание пользователя:

```bash
curl -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","age":30}'
```

Кастомная ошибка:

```bash
curl http://127.0.0.1:8000/errors/check-number/5
```

Кастомная ошибка валидации:

```bash
curl -X POST http://127.0.0.1:8000/users/validated \
  -H "Content-Type: application/json" \
  -d '{"username":"bob","age":18,"email":"bad-email","password":"short"}'
```

## Тесты

Запуск всех тестов:

```bash
pytest
```

Запуск только асинхронных тестов задания 11.2:

```bash
pytest tests/test_users_async.py
```

