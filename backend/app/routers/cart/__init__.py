import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import get_current_user
from app.models.cart import CartItem
from app.models.entities import Product
from app.models.user import User
from app.schemas.cart import CartItemAdd, CartItemOut, CartItemUpdate, CartOut

router = APIRouter(prefix="/api/cart", tags=["cart"])


def _build_item_out(item: CartItem, product: Product) -> CartItemOut:
    return CartItemOut(
        id=item.id,
        product_id=item.product_id,
        quantity=item.quantity,
        name=product.name,
        price=product.price,
        subtotal=product.price * item.quantity,
    )


def _build_cart_out(db: Session, user: User) -> CartOut:
    stmt = (
        select(CartItem, Product)
        .join(Product, Product.id == CartItem.product_id)
        .where(CartItem.user_id == user.id)
    )
    rows = db.execute(stmt).all()
    items = [_build_item_out(item, product) for item, product in rows]
    total = sum((i.subtotal for i in items), start=0)
    return CartOut(items=items, total=total)


def _get_owned_item(db: Session, user: User, item_id: object) -> CartItem:
    item = db.get(CartItem, item_id)
    if item is None or item.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found"
        )
    return item


@router.post("/items", response_model=CartItemOut, status_code=201)
def add_item(
    payload: CartItemAdd,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    product = db.get(Product, payload.product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )
    item = db.scalar(
        select(CartItem).where(
            CartItem.user_id == user.id,
            CartItem.product_id == payload.product_id,
        )
    )
    if item is not None:
        item.quantity += payload.quantity
    else:
        item = CartItem(
            user_id=user.id,
            product_id=payload.product_id,
            quantity=payload.quantity,
        )
        db.add(item)
    db.commit()
    db.refresh(item)
    return _build_item_out(item, product)


@router.get("/", response_model=CartOut)
def get_cart(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    return _build_cart_out(db, user)


@router.patch("/items/{item_id}", response_model=CartOut)
def update_item(
    item_id: uuid.UUID,
    payload: CartItemUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    item = _get_owned_item(db, user, item_id)
    item.quantity = payload.quantity
    db.commit()
    return _build_cart_out(db, user)


@router.delete("/items/{item_id}", response_model=CartOut)
def delete_item(
    item_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    item = _get_owned_item(db, user, item_id)
    db.delete(item)
    db.commit()
    return _build_cart_out(db, user)
