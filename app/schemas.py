from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

BOOKING_STATUSES = ["pending", "confirmed", "completed", "cancelled"]


class BookingBase(BaseModel):
    customer_name: str
    phone: str
    email: EmailStr
    vehicle: str
    service_type: str
    preferred_time: datetime
    notes: Optional[str] = None


class BookingCreate(BookingBase):
    pass


class Booking(BookingBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        orm_mode = True
