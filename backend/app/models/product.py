# app/models/product.py
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.base import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.models.mixins import TimestampMixin
from sqlalchemy.ext.hybrid import hybrid_property

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String, nullable=True)
    price = Column(Float)
    # <-- sửa ở đây: thêm ForeignKey
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"))
    thumbnail = Column(String, nullable=True)

    # Relationship
    variants = relationship(
        "ProductVariant",
        back_populates="product",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    images = relationship(
        "ProductImage",
        back_populates="product",
        cascade="all, delete-orphan"
    )

    category = relationship("Category", back_populates="products")

    @property
    def total_stock(self):
        return sum(variant.stock for variant in self.variants)

class ProductImage(Base, TimestampMixin):
    __tablename__ = "product_images"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    image_url = Column(String, nullable=False)
    is_main = Column(Boolean, default=False)

    product = relationship("Product", back_populates="images")

    @property
    def url(self) -> str:
        return f"/uploads/{self.image_url}" if self.image_url else ""

    @hybrid_property
    def total_stock(self):
        return sum(variant.stock for variant in self.variants)