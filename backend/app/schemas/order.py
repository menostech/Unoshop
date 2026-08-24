import uuid
from decimal import Decimal

from pydantic import BaseModel, Field


class OrderItemOut(BaseModel):
    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class OrderOut(BaseModel):
    id: uuid.UUID
    user_id: int
    status: str
    total: Decimal
    created_at: object
    paid_at: object | None
    shipped_at: object | None
    completed_at: object | None
    items: list[OrderItemOut]


class PayIn(BaseModel):
    simulate: bool = True
