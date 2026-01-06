from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from .database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(120), nullable=False)
    phone = Column(String(50), nullable=False)
    email = Column(String(120), nullable=False)
    vehicle = Column(String(120), nullable=False)
    service_type = Column(String(120), nullable=False)
    preferred_time = Column(DateTime, nullable=False)
    notes = Column(Text)
    status = Column(String(50), default="pending", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
