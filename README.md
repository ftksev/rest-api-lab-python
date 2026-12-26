# Вариант 1: «Последняя коробка»

Сервис резервирования товаров с самовывозом для магазина настольных игр «Третий ход».
Сервис создаёт резервы, отменяет их и показывает доступные остатки. Состояние хранится
в памяти процесса; новый запуск загружает начальные данные из конфигурации.

## Структура

```
.
├── app.py                  # HTTP-слой на FastAPI: маршруты, схемы, обработка ошибок
├── service.py              # бизнес-логика: ReservationService, BusinessError
├── examples/
│   └── config.json         # начальные данные: {"stock": {"A": 5}}
├── tests/
│   ├── test_service.py     # прямые тесты класса без HTTP
│   └── test_api.py         # HTTP-тесты через TestClient
├── requirements-dev.txt    # фиксированные версии зависимостей
├── pyproject.toml          # настройки Ruff
├── .github/workflows/ci.yml
└── README.md
```

## Требования

- Python 3.12

## Установка

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

## Запуск

Из корня репозитория:

```bash
python -m uvicorn app:app
```

Сервер доступен по адресу `http://127.0.0.1:8000`.
Интерактивная документация: `http://127.0.0.1:8000/docs`.

По умолчанию сервис читает `examples/config.json`. Другой файл можно передать
через переменную окружения `APP_CONFIG`:

```bash
# Linux/macOS
APP_CONFIG=path/to/config.json python -m uvicorn app:app

# Windows PowerShell
$env:APP_CONFIG="path/to/config.json"; python -m uvicorn app:app
```

## HTTP API

| Метод | Путь | Успех | Бизнес-ошибки |
|---|---|---|---|
| `POST` | `/reservations` | `201` `{"id": "..."}` | `409 duplicate_id`, `404 unknown_sku`, `422 invalid_quantity`, `409 insufficient_stock` |
| `DELETE` | `/reservations/{id}` | `204`, пустое тело | `404 not_active` |
| `GET` | `/state` | `200` `{"available": {...}, "active_ids": [...]}` | — |

Тело бизнес-ошибки: `{"detail": "код_ошибки"}`.

Порядок проверок при создании резерва:
1. ID уже использовался в успешном резерве — `409 duplicate_id`.
2. Артикул отсутствует в начальных данных — `404 unknown_sku`.
3. Количество меньше 1 — `422 invalid_quantity`.
4. Доступного остатка не хватает — `409 insufficient_stock`.

## Демонстрационный сценарий

Начальные данные: `examples/config.json` → `{"stock": {"A": 5}}`.
Запустите сервер и выполните запросы последовательно.

### 1. Начальное состояние

```bash
curl http://127.0.0.1:8000/state
```

Ожидаемый ответ `200`:

```json
{"available":{"A":5},"active_ids":[]}
```

### 2. Резерв всех пяти единиц под `r1`

```bash
curl -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"id":"r1","sku":"A","quantity":5}'
```

Ожидаемый ответ `201`:

```json
{"id":"r1"}
```

### 3. Попытка резерва `r2` на одну единицу

```bash
curl -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"id":"r2","sku":"A","quantity":1}'
```

Ожидаемый ответ `409`:

```json
{"detail":"insufficient_stock"}
```

Проверка, что отказ не изменил состояние:

```bash
curl http://127.0.0.1:8000/state
```

Ожидаемый ответ `200`:

```json
{"available":{"A":0},"active_ids":["r1"]}
```

### 4. Отмена `r1`

```bash
curl -X DELETE http://127.0.0.1:8000/reservations/r1
```

Ожидаемый ответ `204` с пустым телом.

### 5. Повторный резерв `r2`

```bash
curl -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"id":"r2","sku":"A","quantity":1}'
```

Ожидаемый ответ `201`:

```json
{"id":"r2"}
```

### 6. Итоговое состояние

```bash
curl http://127.0.0.1:8000/state
```

Ожидаемый ответ `200`:

```json
{"available":{"A":4},"active_ids":["r2"]}
```

> **Windows / PowerShell.** В PowerShell `curl` — это псевдоним для `Invoke-WebRequest`,
> а символ `\` не переносит строку. Используйте `curl.exe` и пишите команду в одну
> строку, либо передавайте JSON из файла (`-d "@payload.json"`), либо применяйте
> `Invoke-RestMethod`:
>
> ```powershell
> Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/reservations `
>   -ContentType "application/json" `
>   -Body '{"id":"r1","sku":"A","quantity":5}'
> ```

## Тесты и линтер

```bash
python -m pytest -q
ruff check .
```

Ожидается: все тесты проходят, Ruff не находит ошибок.

## GitHub Actions

Workflow `.github/workflows/ci.yml` запускается на `push` и `pull_request` в ветку `main`,
устанавливает Python 3.12 и зависимости из `requirements-dev.txt`, затем выполняет
`python -m pytest -q` и `ruff check .`. Ошибка любой проверки делает запуск неуспешным.

В одном PR показаны два запуска: сначала падение из-за теста, затем успешный запуск
после исправления.

- Запуск с ошибкой: https://github.com/ftksev/rest-api-lab-python/actions/runs/51965028079
- Запуск после исправления: https://github.com/ftksev/rest-api-lab-python/actions/runs/51966582938