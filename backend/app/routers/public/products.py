import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material, Model, Product, ProductModelBinding
from app.schemas.product import (
    ProductDetailOut,
    ProductSummary,
    PublicMaterialOut,
    PublicModelOut,
)

router = APIRouter(tags=["public products"])


@router.get("/api/products/", response_model=list[ProductSummary])
def list_products(db: Annotated[Session, Depends(get_db)]):
    products = db.scalars(
        select(Product)
        .where(Product.published == True)  # noqa: E712
        .order_by(Product.created_at.desc())
    ).all()
    return [
        ProductSummary(
            id=p.id,
            name=p.name,
            price=p.price,
            stock=p.stock,
            published=p.published,
        )
        for p in products
    ]


@router.get("/api/products/{product_id}", response_model=ProductDetailOut)
def get_product_detail(
    product_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    binding = db.scalar(
        select(ProductModelBinding).where(ProductModelBinding.product_id == product_id)
    )
    model_out = None
    materials_out: list[PublicMaterialOut] = []
    if binding is not None:
        model = db.get(Model, binding.model_id)
        if model is not None:
            model_out = PublicModelOut(
                id=model.id,
                name=model.name,
                asset_url=f"/api/assets/models/{model.id}",
            )
        for raw_id in binding.material_order:
            material = db.get(Material, uuid.UUID(raw_id))
            if material is not None:
                materials_out.append(
                    PublicMaterialOut(
                        id=material.id,
                        name=material.name,
                        asset_url=f"/api/assets/materials/{material.id}",
                    )
                )
    return ProductDetailOut(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        published=product.published,
        model=model_out,
        materials=materials_out,
    )