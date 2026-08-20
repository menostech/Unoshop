import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material, Model, Product, ProductModelBinding
from app.schemas.product import (
    AdminProductOut,
    BindingIn,
    BindingOut,
    ProductCreate,
)

router = APIRouter(prefix="/products", tags=["admin products"])


def _get_product_or_404(db: Session, product_id: uuid.UUID) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _binding_out(binding: ProductModelBinding) -> BindingOut:
    return BindingOut(
        product_id=binding.product_id,
        model_id=binding.model_id,
        material_ids=[uuid.UUID(m) for m in binding.material_order],
    )


@router.post("", response_model=AdminProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    db: Annotated[Session, Depends(get_db)],
):
    product = Product(name=payload.name)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("", response_model=list[AdminProductOut])
def list_products(db: Annotated[Session, Depends(get_db)]):
    products = db.scalars(select(Product).order_by(Product.created_at.desc())).all()
    bindings = db.scalars(select(ProductModelBinding)).all()
    by_product = {b.product_id: b for b in bindings}
    outs: list[AdminProductOut] = []
    for product in products:
        out = AdminProductOut.model_validate(product)
        binding = by_product.get(product.id)
        if binding is not None:
            out.binding = _binding_out(binding)
        outs.append(out)
    return outs


@router.put("/{product_id}/binding", response_model=BindingOut)
def upsert_binding(
    product_id: uuid.UUID,
    payload: BindingIn,
    db: Annotated[Session, Depends(get_db)],
):
    _get_product_or_404(db, product_id)
    if db.get(Model, payload.model_id) is None:
        raise HTTPException(status_code=404, detail="Model not found")
    for material_id in payload.material_ids:
        if db.get(Material, material_id) is None:
            raise HTTPException(status_code=404, detail="Material not found")
    binding = db.scalar(
        select(ProductModelBinding).where(ProductModelBinding.product_id == product_id)
    )
    material_order = [str(m) for m in payload.material_ids]
    if binding is None:
        binding = ProductModelBinding(
            product_id=product_id,
            model_id=payload.model_id,
            material_order=material_order,
        )
        db.add(binding)
    else:
        binding.model_id = payload.model_id
        binding.material_order = material_order
    db.commit()
    db.refresh(binding)
    return _binding_out(binding)