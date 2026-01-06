import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from . import crud, database, models, schemas

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="CarwashX Booking")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

models.Base.metadata.create_all(bind=database.engine)


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    bookings = crud.get_recent_bookings(db)
    meta_pixel = os.getenv("META_PIXEL_ID", "")
    google_tag = os.getenv("GOOGLE_TAG_ID", "")
    tiktok_pixel = os.getenv("TIKTOK_PIXEL_ID", "")
    site_name = os.getenv("SITE_NAME", "CarwashX Gothenburg")

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "bookings": bookings,
            "meta_pixel": meta_pixel,
            "google_tag": google_tag,
            "tiktok_pixel": tiktok_pixel,
            "site_name": site_name,
        },
    )


class BookingCreateForm(BaseModel):
    customer_name: str
    phone: str
    email: EmailStr
    vehicle: str
    service_type: str
    preferred_time: datetime
    notes: Optional[str] = None


@app.post("/bookings")
def create_booking(
    request: Request,
    customer_name: str = Form(...),
    phone: str = Form(...),
    email: EmailStr = Form(...),
    vehicle: str = Form(...),
    service_type: str = Form(...),
    preferred_time: str = Form(...),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    try:
        preferred_dt = datetime.fromisoformat(preferred_time)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=f"Invalid date: {err}")

    booking_in = schemas.BookingCreate(
        customer_name=customer_name,
        phone=phone,
        email=email,
        vehicle=vehicle,
        service_type=service_type,
        preferred_time=preferred_dt,
        notes=notes,
    )
    booking = crud.create_booking(db, booking_in)

    # Redirect back to home with a success message
    url = request.url_for("home") + "?created=true"
    response = RedirectResponse(url=url, status_code=status.HTTP_303_SEE_OTHER)
    return response


@app.get("/manage", response_class=HTMLResponse)
def manage_bookings(request: Request, secret: str, db: Session = Depends(get_db)):
    admin_token = os.getenv("ADMIN_TOKEN")
    if not admin_token or secret != admin_token:
        raise HTTPException(status_code=403, detail="Invalid admin token")

    bookings = crud.get_all_bookings(db)
    return templates.TemplateResponse(
        "manage.html", {"request": request, "bookings": bookings, "admin_token": admin_token}
    )


class UpdateStatus(BaseModel):
    status: str


@app.post("/bookings/{booking_id}/status")
def update_booking_status(
    booking_id: int,
    status_value: str = Form(...),
    secret: str = Form(...),
    db: Session = Depends(get_db),
):
    admin_token = os.getenv("ADMIN_TOKEN")
    if not admin_token or secret != admin_token:
        raise HTTPException(status_code=403, detail="Invalid admin token")

    if status_value not in schemas.BOOKING_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")

    booking = crud.update_booking_status(db, booking_id, status_value)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    return RedirectResponse(url="/manage?secret=" + secret, status_code=status.HTTP_303_SEE_OTHER)


@app.get("/api/bookings", response_model=List[schemas.Booking])
def list_bookings(db: Session = Depends(get_db)):
    return crud.get_all_bookings(db)


@app.get("/health")
def health_check():
    return {"status": "ok"}
