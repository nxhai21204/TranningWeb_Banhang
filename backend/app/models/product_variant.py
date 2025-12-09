from sqlalchemy import Column, String, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.database.base import Base


class ProductVariant(Base):
    __tablename__ = "product_variants"
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    size = Column(String)
    color = Column(String)
    stock = Column(Integer, default=0)  # số lượng hiện tại

    product = relationship("Product", back_populates="variants")
    inventory_logs = relationship("Inventory", back_populates="variant")

