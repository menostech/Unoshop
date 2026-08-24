import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str
    price: Decimal
    stock: int
    published: bool
    created_at: datetime
    updated_at: datetime


class ProductSummary(BaseModel):
    id: uuid.UUID
    name: str
    price: Decimal
    stock: int
    published: bool


class BindingIn(BaseModel):
    model_id: uuid.UUID
    material_ids: list[uuid.UUID] = Field(min_length=1)


class BindingOut(BaseModel):
    product_id: uuid.UUID
    model_id: uuid.UUID
    material_ids: list[uuid.UUID]


class AdminProductOut(ProductOut):
    binding: BindingOut | None = None


class PublicModelOut(BaseModel):
    id: uuid.UUID
    name: str
    asset_url: str


class PublicMaterialOut(BaseModel):
    id: uuid.UUID
    name: str
    asset_url: str


class ProductDetailOut(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    price: Decimal
    stock: int
    published: bool
    model: PublicModelOut | None = None
    materials: list[PublicMaterialOut] = []