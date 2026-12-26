# Вариант 1: «Последняя коробка»

Сервис резервирования товаров с самовывозом: создаёт резервы, отменяет их и показывает доступные остатки.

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