import pytest
from fastapi.testclient import TestClient

from app import app, service


@pytest.fixture(autouse=True)
def reset_state():
    service.stock = dict(service.initial_stock)
    service.active_ids.clear()
    service.used_ids.clear()
    service.reservations.clear()


client = TestClient(app)


def test_state_initial():
    r = client.get("/state")
    assert r.status_code == 200
    assert r.json() == {"available": {"A": 5}, "active_ids": []}


def test_create_reservation_success():
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 3})
    assert r.status_code == 201
    assert r.json() == {"id": "r1"}
    assert client.get("/state").json() == {"available": {"A": 2}, "active_ids": ["r1"]}


def test_cancel_reservation_success():
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 5})
    r = client.delete("/reservations/r1")
    assert r.status_code == 204
    assert r.text == ""
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}


def test_duplicate_id():
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json()["detail"] == "duplicate_id"


def test_unknown_sku():
    r = client.post("/reservations", json={"id": "r1", "sku": "Z", "quantity": 1})
    assert r.status_code == 404
    assert r.json()["detail"] == "unknown_sku"


def test_invalid_quantity():
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 0})
    assert r.status_code == 422
    assert r.json()["detail"] == "invalid_quantity"


def test_insufficient_stock():
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 6})
    assert r.status_code == 409
    assert r.json()["detail"] == "insufficient_stock"


def test_cancel_not_active():
    r = client.delete("/reservations/nope")
    assert r.status_code == 404
    assert r.json()["detail"] == "not_active"


def test_missing_required_field():
    r = client.post("/reservations", json={"id": "r1", "sku": "A"})
    assert r.status_code == 422


def test_invalid_json():
    r = client.post(
        "/reservations",
        content="{not json",
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 422


def test_invalid_id_pattern():
    r = client.post("/reservations", json={"id": "bad id!", "sku": "A", "quantity": 1})
    assert r.status_code == 422


def test_control_scenario():
    assert client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 5}).status_code == 201

    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json()["detail"] == "insufficient_stock"

    assert client.get("/state").json() == {"available": {"A": 0}, "active_ids": ["r1"]}

    assert client.delete("/reservations/r1").status_code == 204
    assert client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1}).status_code == 201
    assert client.get("/state").json() == {"available": {"A": 4}, "active_ids": ["r2"]}


def test_rejected_id_stays_free():
    assert client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 6}).status_code == 409
    assert client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1}).status_code == 201


def test_used_id_stays_busy_after_cancel():
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    client.delete("/reservations/r1")
    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json()["detail"] == "duplicate_id"