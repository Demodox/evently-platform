from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import update, select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.event import Event
from app.models.booking import Booking

def _as_utc(value: datetime) -> datetime:
    
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)

def book_tickets(db: Session, user_id: int, event_id: int, tickets: int):
    if tickets < 1:
        raise HTTPException(status_code=422, detail="Tickets must be at least 1")
    event = db.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if _as_utc(event.event_datetime) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="This event has already started")
    if event.available_seats < tickets:
        raise HTTPException(status_code=409, detail="Not enough seats available")

    event.available_seats -= tickets
    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        tickets=tickets,
        total_price=Decimal(event.ticket_price) * tickets,
        status="confirmed",
    )
    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking
    except Exception:
        db.rollback()
        raise

def cancel_booking(db: Session, user_id: int, booking_id: int):
    booking = db.scalar(select(Booking).where(Booking.id == booking_id).with_for_update())
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user_id:
        raise HTTPException(status_code=403, detail="You cannot cancel another user's booking")
    if booking.status == "cancelled":
        raise HTTPException(status_code=409, detail="Booking is already cancelled")

    event = db.scalar(select(Event).where(Event.id == booking.event_id).with_for_update())
    if _as_utc(event.event_datetime) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="Cancellation is not allowed after the event starts")

    try:
        booking.status = "cancelled"
        event.available_seats += booking.tickets
        db.commit()
        db.refresh(booking)
        return booking
    except Exception:
        db.rollback()
        raise
