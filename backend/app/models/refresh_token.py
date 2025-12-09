from sqlalchemy import Column, Integer, ForeignKey, String, DateTime
from app.database.base import Base
from app.models.mixins import TimestampMixin
from datetime import datetime

class RefreshToken(Base, TimestampMixin):
    __tablename__ = "refresh_tokens"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, nullable=False, unique=True)  # store hashed token ideally
    expires_at = Column(DateTime, nullable=False)
