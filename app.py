import json
import os
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from service import BusinessError, ReservationService


def load_config() -> dict[str, Any]:
    path = os.environ.get("APP_CONFIG", "examples/config.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


app = FastAPI(title="Last Box — Variant 1")
service = ReservationService(load_config())


class ReservationCreate(BaseModel):
    id: str = Field(..., min_length=1, pattern=r"^[A-Za-z0-9_-]+$")
    sku: str
    quantity: int


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.code})


@app.post("/reservations", status_code=201)
def create_reservation(payload: ReservationCreate):
    service.reserve(payload.id, payload.sku, payload.quantity)
    return {"id": payload.id}


@app.delete("/reservations/{res_id}", status_code=204)
def cancel_reservation(res_id: str):
    service.cancel(res_id)
    return None


@app.get("/state")
def get_state():
    return service.state()