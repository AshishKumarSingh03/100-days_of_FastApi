# Schemas for E-commerce API
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Annotated


class CustomerBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    price: float = Field(..., gt=0)
    description: str | None = None
    stock: int = Field(default=0, ge=0)


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    category: str | None = None


class OrderBase(BaseModel):
    quantity: int = Field(..., gt=0)


class OrderCreate(OrderBase):
    customer_id: int
    product_id: int


class OrderResponse(OrderBase):
    id: int
    customer_id: int
    product_id: int
    total_price: float
    status: str
    created_at: datetime
