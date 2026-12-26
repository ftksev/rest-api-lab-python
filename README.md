# Вариант 1: «Последняя коробка»

Сервис резервирования товаров с самовывозом: создаёт резервы, отменяет их и показывает остатки.
Состояние хранится в памяти; при запуске читается `examples/config.json`.

## Структура

- `service.py` — бизнес-логика (`ReservationService`, `BusinessError`), не зависит от FastAPI
- `app.py` — HTTP-слой на FastAPI
- `tests/test_service.py` — прямые тесты класса
- `tests/test_api.py` — HTTP-тесты

## Установка

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

## Запуск

```bash
python -m uvicorn app:app
```

Сервер: `http://127.0.0.1:8000`, Swagger: `http://127.0.0.1:8000/docs`.

Альтернативный конфиг:

```bash
APP_CONFIG=path/to/config.json python -m uvicorn app:app
# Windows PowerShell: $env:APP_CONFIG="path/to/config.json"; python -m uvicorn app:app
```

## Демонстрационный сценарий

Начальные данные: `{"stock": {"A": 5}}`.

### 1. Начальное состояние

```bash
curl http://127.0.0.1:8000/state
```

Ответ `200`: `{"available":{"A":5},"active_ids":[]}`

### 2. Резерв `r1` на 5 единиц

```bash
curl -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"id":"r1","sku":"A","quantity":5}'
```

Ответ `201`: `{"id":"r1"}`

### 3. Попытка `r2` на 1 единицу

```bash
curl -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"id":"r2","sku":"A","quantity":1}'
```

Ответ `409`: `{"detail":"insufficient_stock"}`

Проверка состояния после отказа:

```bash
curl http://127.0.0.1:8000/state
```

Ответ `200`: `{"available":{"A":0},"active_ids":["r1"]}`

### 4. Отмена `r1`

```bash
curl -X DELETE http://127.0.0.1:8000/reservations/r1
```

Ответ `204`, пустое тело.

### 5. Повторный резерв `r2`

```bash
curl -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"id":"r2","sku":"A","quantity":1}'
```

Ответ `201`: `{"id":"r2"}`

### 6. Итоговое состояние

```bash
curl http://127.0.0.1:8000/state
```

Ответ `200`: `{"available":{"A":4},"active_ids":["r2"]}`

> **PowerShell:** используйте `curl.exe` в одну строку или `Invoke-RestMethod`, например:
> `Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/reservations -ContentType "application/json" -Body '{"id":"r1","sku":"A","quantity":5}'`

## Тесты и линтер

```bash
python -m pytest -q
ruff check .
```

## GitHub Actions

Workflow `.github/workflows/ci.yml` запускается на `push` и `pull_request` в `main`, ставит Python 3.12 и зависимости из `requirements-dev.txt`, выполняет `python -m pytest -q` и `ruff check .`.

- Запуск с ошибкой: <ССЫЛКА_1>
- Запуск после исправления: <ССЫЛКА_2>
