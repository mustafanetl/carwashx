from sqlalchemy.orm import Session

from . import models, schemas


def create_booking(db: Session, booking_in: schemas.BookingCreate) -> models.Booking:
    booking = models.Booking(**booking_in.dict())
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_recent_bookings(db: Session, limit: int = 8):
    return (
        db.query(models.Booking)
        .order_by(models.Booking.created_at.desc())
        .limit(limit)
        .all()
    )


def get_all_bookings(db: Session):
    return db.query(models.Booking).order_by(models.Booking.created_at.desc()).all()


def update_booking_status(db: Session, booking_id: int, status_value: str):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        return None

    booking.status = status_value
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking
