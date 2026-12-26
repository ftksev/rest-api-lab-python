from typing import Any


class BusinessError(Exception):
    """Бизнес-ошибка: код для API и HTTP-статус."""

    def __init__(self, code: str, status: int):
        self.code = code
        self.status = status
        super().__init__(code)


class ReservationService:
    """Хранит состояние в памяти и применяет правила варианта 1."""

    def __init__(self, config: dict[str, Any]):
        self.initial_stock: dict[str, int] = dict(config["stock"])
        self.stock: dict[str, int] = dict(config["stock"])
        self.active_ids: set[str] = set()
        self.used_ids: set[str] = set()
        self.reservations: dict[str, dict[str, Any]] = {}

    def reserve(self, res_id: str, sku: str, quantity: int) -> None:
        if res_id in self.used_ids:
            raise BusinessError("duplicate_id", 409)
        if sku not in self.stock:
            raise BusinessError("unknown_sku", 404)
        if quantity < 1:
            raise BusinessError("invalid_quantity", 422)
        if self.stock[sku] < quantity:
            raise BusinessError("insufficient_stock", 409)

        self.stock[sku] -= quantity
        self.active_ids.add(res_id)
        self.used_ids.add(res_id)
        self.reservations[res_id] = {"sku": sku, "quantity": quantity}

    def cancel(self, res_id: str) -> None:
        if res_id not in self.active_ids:
            raise BusinessError("not_active", 404)
        record = self.reservations.pop(res_id)
        self.stock[record["sku"]] += record["quantity"]
        self.active_ids.remove(res_id)

    def state(self) -> dict[str, Any]:
        return {
            "available": dict(self.stock),
            "active_ids": sorted(self.active_ids),
        }