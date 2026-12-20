from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID


class ProductRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    sku: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9._-]+$")
    description: str = Field(max_length=5000)
    price: Decimal = Field(gt=0, le=1000000, decimal_places=2)
    stock: int = Field(ge=0, le=1000000)
    category_id: UUID


class ProductResponse(BaseModel):
    id: UUID
    sku: str
    name: str
    price: Decimal
    stock: int
    description: str
    category_id: UUID
    image_url: str | None
    rating_avg: float | None
    reviews_count: int
    is_seed: bool
    is_available: bool
    created_at: datetime
    updated_at: datetime


class ProductsPage(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    size: int
    pages: int


class CartItemAddRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: UUID
    quantity: int = Field(ge=1, le=100)


class ProductPriceUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    price: Decimal = Field(
        gt=0,
        le=1_000_000,
        decimal_places=2,
    )