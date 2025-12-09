from sqlalchemy import Column, Integer, ForeignKey, DateTime, Numeric, String
from sqlalchemy.orm import relationship
import enum
from sqlalchemy.sql import func
from app.database.base import Base

class OrderStatus(str, enum.Enum):
    pending = "pending"        # vừa tạo
    confirmed = "confirmed"    # admin confirm
    paid = "paid"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
    refunded = "refunded"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(30), nullable=False, default="pending")  # pending, waiting_payment, paid, confirmed, shipped, completed, canceled, refunded
    total_amount = Column(Numeric(12,2), default=0)
    payment_status = Column(String(30), default="unpaid")  # unpaid, paid, refunded
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    user = relationship("User", back_populates="orders")
