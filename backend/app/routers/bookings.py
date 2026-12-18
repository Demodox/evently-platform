from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.event import Event
from app.schemas.booking import BookingOut
from app.services.booking_service import cancel_booking

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

@router.get("/me")
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(
        select(Booking, Event.name, Event.venue, Event.event_datetime)
        .join(Event, Booking.event_id == Event.id)
        .where(Booking.user_id == user.id)
        .order_by(Booking.booked_at.desc())
    ).all()
    return [
        {
            "id": booking.id, "event_id": booking.event_id, "tickets": booking.tickets,
            "total_price": booking.total_price, "booked_at": booking.booked_at,
            "status": booking.status, "event_name": name, "venue": venue,
            "event_datetime": event_datetime
        }
        for booking, name, venue, event_datetime in rows
    ]

@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return cancel_booking(db, user.id, booking_id)
