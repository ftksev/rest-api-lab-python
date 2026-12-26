import pytest

from service import BusinessError, ReservationService


def make_service() -> ReservationService:
    return ReservationService({"stock": {"A": 5}})


def test_reserve_and_state():
    svc = make_service()
    svc.reserve("r1", "A", 5)
    assert svc.state() == {"available": {"A": 0}, "active_ids": ["r1"]}


def test_cancel_restores():
    svc = make_service()
    svc.reserve("r1", "A", 5)
    svc.cancel("r1")
    assert svc.state() == {"available": {"A": 5}, "active_ids": []}


def test_duplicate_id_direct():
    svc = make_service()
    svc.reserve("r1", "A", 1)
    with pytest.raises(BusinessError) as exc:
        svc.reserve("r1", "A", 1)
    assert (exc.value.code, exc.value.status) == ("duplicate_id", 409)


def test_unknown_sku_direct():
    svc = make_service()
    with pytest.raises(BusinessError) as exc:
        svc.reserve("r1", "Z", 1)
    assert (exc.value.code, exc.value.status) == ("unknown_sku", 404)


def test_invalid_quantity_direct():
    svc = make_service()
    with pytest.raises(BusinessError) as exc:
        svc.reserve("r1", "A", 0)
    assert (exc.value.code, exc.value.status) == ("invalid_quantity", 422)


def test_insufficient_stock_direct():
    svc = make_service()
    with pytest.raises(BusinessError) as exc:
        svc.reserve("r1", "A", 6)
    assert (exc.value.code, exc.value.status) == ("insufficient_stock", 409)


def test_not_active_direct():
    svc = make_service()
    with pytest.raises(BusinessError) as exc:
        svc.cancel("nope")
    assert (exc.value.code, exc.value.status) == ("not_active", 404)


def test_rejected_id_stays_free_direct():
    svc = make_service()
    with pytest.raises(BusinessError):
        svc.reserve("r1", "A", 6)
    svc.reserve("r1", "A", 1)
    assert svc.state()["available"] == {"A": 4}


def test_used_id_stays_busy_after_cancel_direct():
    svc = make_service()
    svc.reserve("r1", "A", 1)
    svc.cancel("r1")
    with pytest.raises(BusinessError) as exc:
        svc.reserve("r1", "A", 1)
    assert exc.value.code == "duplicate_id"


def test_control_scenario_direct():
    svc = make_service()
    svc.reserve("r1", "A", 5)
    with pytest.raises(BusinessError) as exc:
        svc.reserve("r2", "A", 1)
    assert exc.value.code == "insufficient_stock"
    assert svc.state() == {"available": {"A": 0}, "active_ids": ["r1"]}
    svc.cancel("r1")
    svc.reserve("r2", "A", 1)
    assert svc.state() == {"available": {"A": 4}, "active_ids": ["r2"]}