
from sqlalchemy import Column, String, Float, DateTime, JSON
from datetime import datetime, timezone
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=False, index=True)
    restaurant_id = Column(String, nullable=False)
    items = Column(JSON, nullable=False)
    subtotal = Column(Float, nullable=False)
    delivery_fee = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default="PENDING")
    confirmation_id = Column(String, unique=True, index=True)
    confirmation_expires_at = Column(DateTime)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )
