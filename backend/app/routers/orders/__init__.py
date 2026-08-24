from datetime import datetime, timezone
from decimal import Decimal
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import get_current_user
from app.models.cart import CartItem
from app.models.entities import Product
from app.models.order import Order, OrderItem
from app.models.user import User
from app.schemas.order import OrderItemOut, OrderOut, PayIn

router = APIRouter(prefix="/api/orders", tags=["orders"])


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _build_order_out(order: Order) -> OrderOut:
    items = [
        OrderItemOut(
            id=item.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            subtotal=item.unit_price * item.quantity,
        )
        for item in order.items
    ]
    return OrderOut(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total=order.total,
        created_at=order.created_at,
        paid_at=order.paid_at,
        shipped_at=order.shipped_at,
        completed_at=order.completed_at,
        items=items,
    )


def _get_owned_order(db: Session, user: User, order_id: object) -> Order:
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Order not found"
        )
    return order


@router.post("/checkout", response_model=OrderOut, status_code=201)
def checkout(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    rows = db.execute(
        select(CartItem, Product)
        .join(Product, Product.id == CartItem.product_id)
        .where(CartItem.user_id == user.id)
    ).all()
    if not rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Cart is empty"
        )

    total = Decimal("0")
    order_items: list[OrderItem] = []
    for item, product in rows:
        product = db.get(Product, product.id)
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Insufficient stock for product {product.id}",
            )
        product.stock -= item.quantity
        unit_price = product.price
        total += unit_price * item.quantity
        order_items.append(
            OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                unit_price=unit_price,
            )
        )

    order = Order(user_id=user.id, status="pending", total=total)
    order.items = order_items
    db.add(order)

    for item, _ in rows:
        db.delete(item)

    db.commit()
    db.refresh(order)
    return _build_order_out(order)


@router.post("/{order_id}/pay", response_model=OrderOut)
def pay(
    order_id: uuid.UUID,
    payload: PayIn,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    order = _get_owned_order(db, user, order_id)
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Order is not pending"
        )
    order.status = "paid"
    order.paid_at = _utcnow()
    db.commit()
    db.refresh(order)
    return _build_order_out(order)


@router.get("/", response_model=list[OrderOut])
def list_orders(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    orders = db.execute(
        select(Order)
        .where(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
    ).scalars().all()
    return [_build_order_out(order) for order in orders]


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    order = _get_owned_order(db, user, order_id)
    return _build_order_out(order)
