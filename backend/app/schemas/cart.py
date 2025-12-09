from pydantic import BaseModel
from typing import List


# =========================
# INPUT SCHEMA
# =========================

class CartItemCreate(BaseModel):
    product_variant_id: int
    quantity: int


# Alias để tránh lỗi import cũ
CartItemAdd = CartItemCreate


# =========================
# OUTPUT SCHEMAS
# =========================

class CartItemRead(BaseModel):
    id: int
    product_variant_id: int
    quantity: int
    price: float

    class Config:
        orm_mode = True


class CartRead(BaseModel):
    id: int
    user_id: int
    items: List[CartItemRead]
    total: float = 0.0

    class Config:
        orm_mode = True


# =========================
# RESPONSE FOR FE
# (dùng cho /cart, /cart/add, /cart/remove)
# =========================

class CartResponse(BaseModel):
    items: List[CartItemRead]
    total: float

    class Config:
        orm_mode = True
