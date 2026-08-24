from datetime import datetime, timezone
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import require_admin
from app.models.entities import Product
from app.models.order import Order, OrderItem
from app.models.user import User
from app.schemas.admin import PublishIn, RoleIn, TransitionIn
from app.schemas.order import OrderOut

router = APIRouter(prefix="/api/admin", tags=["commerce admin"])


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _build_order_out(order: Order) -> OrderOut:
    from app.schemas.order import OrderItemOut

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


@router.get("/orders", response_model=list[OrderOut])
def list_orders(
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    orders = (
        db.execute(select(Order).order_by(Order.created_at.desc()))
        .scalars()
        .all()
    )
    return [_build_order_out(order) for order in orders]


@router.post("/orders/{order_id}/transition", response_model=OrderOut)
def transition_order(
    order_id: uuid.UUID,
    payload: TransitionIn,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )

    target = payload.status
    current = order.status

    legal = False
    if target == "shipped":
        legal = current == "paid"
    elif target == "completed":
        legal = current == "shipped"
    elif target == "cancelled":
        legal = current in ("pending", "paid")

    if not legal:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Invalid transition"
        )

    if target == "shipped":
        order.shipped_at = _utcnow()
    elif target == "completed":
        order.completed_at = _utcnow()
    elif target == "cancelled":
        for item in order.items:
            product = db.get(Product, item.product_id)
            if product is not None:
                product.stock += item.quantity

    order.status = target
    db.commit()
    db.refresh(order)
    return _build_order_out(order)


@router.post("/users/{user_id}/role", status_code=200)
def set_user_role(
    user_id: int,
    payload: RoleIn,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    if payload.role not in ("customer", "admin"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role"
        )
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "role": user.role}


@router.get("/commerce-products", response_model=list[dict])
def list_commerce_products(
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    products = db.execute(select(Product)).scalars().all()
    return [
        {
            "id": product.id,
            "name": product.name,
            "price": product.price,
            "stock": product.stock,
            "published": product.published,
        }
        for product in products
    ]


@router.get("/users", response_model=list[dict])
def list_users(
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    users = db.execute(select(User)).scalars().all()
    return [
        {"id": user.id, "email": user.email, "role": user.role}
        for user in users
    ]


@router.post("/products/{product_id}/publish", status_code=200)
def publish_product(
    product_id: uuid.UUID,
    payload: PublishIn,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[User, Depends(require_admin)],
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    product.published = payload.published
    db.commit()
    db.refresh(product)
    return {"id": product.id, "published": product.published}
