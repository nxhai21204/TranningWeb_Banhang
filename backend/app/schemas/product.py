from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List

class ProductVariantCreate(BaseModel):
    size: str = Field(..., description="Kích thước")
    color: str = Field(..., description="Màu")
    quantity: int = Field(0, ge=0, description="Số lượng khởi tạo")

class ProductVariantRead(BaseModel):
    id: int
    product_id: int
    size: str
    color: str
    stock: int

    class Config:
        orm_mode = True

class ProductImageCreate(BaseModel):
    url: str
    is_main: Optional[bool] = False

class ProductImageRead(BaseModel):
    id: int
    url: str
    is_main: Optional[bool] = False
    model_config = ConfigDict(from_attributes=True)

class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category_id: int
    images: List[ProductImageCreate] = []

class ProductRead(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    category_id: int
    thumbnail: Optional[str] = None
    variants: List[ProductVariantRead] = []
    images: List[ProductImageRead] = []

    total_stock: int  # thêm trường tổng stock

    model_config = ConfigDict(from_attributes=True)

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[int] = None
    variants: Optional[List[ProductVariantCreate]] = None
    images: Optional[List[ProductImageCreate]] = None
