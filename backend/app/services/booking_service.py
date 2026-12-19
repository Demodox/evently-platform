
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.booking import Booking
from app.models.payment import Payment


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def _get_existing_booking(
    db: Session,
    user_id: int,
    idempotency_key: str,
    event_id: int,
    tickets: int,
):
    booking = db.scalar(
        select(Booking).where(
            Booking.user_id == user_id,
            Booking.idempotency_key == idempotency_key,
        )
    )

    if booking:
        if booking.event_id != event_id or booking.tickets != tickets:
            raise HTTPException(
                status_code=409,
                detail="Idempotency key already used with different booking details",
            )

    return booking


def book_tickets(
    db: Session,
    user_id: int,
    event_id: int,
    tickets: int,
    idempotency_key: str | None = None,
):
    if tickets < 1:
        raise HTTPException(
            status_code=422,
            detail="Tickets must be at least 1",
        )

    # Validate and normalize the optional idempotency key.
    if idempotency_key is not None:
        idempotency_key = idempotency_key.strip()

        if not idempotency_key:
            raise HTTPException(
                status_code=422,
                detail="Idempotency key cannot be empty",
            )

        if len(idempotency_key) > 255:
            raise HTTPException(
                status_code=422,
                detail="Idempotency key cannot exceed 255 characters",
            )

        # First check: fast path for an already completed request.
        existing_booking = _get_existing_booking(
            db, user_id, idempotency_key, event_id, tickets
        )

        if existing_booking:
            return existing_booking

    # Lock the event row. Concurrent bookings for this event
    # must wait until the current transaction completes.
    event = db.scalar(
        select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    )

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Second check: essential for simultaneous requests.
    # A competing request may have committed while we waited
    # for the event lock.
    if idempotency_key is not None:
        existing_booking = _get_existing_booking(
            db, user_id, idempotency_key, event_id, tickets
        )

        if existing_booking:
            return existing_booking

    if _as_utc(event.event_datetime) <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=409,
            detail="This event has already started",
        )

    if event.available_seats < tickets:
        raise HTTPException(
            status_code=409,
            detail="Not enough seats available",
        )

    event.available_seats -= tickets

    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        tickets=tickets,
        total_price=Decimal(event.ticket_price) * tickets,
        idempotency_key=idempotency_key,
        status="confirmed",
    )

    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking

    except IntegrityError:
        db.rollback()

        # Handles a unique-constraint collision, including
        # requests using the same key for different events.
        if idempotency_key is not None:
            existing_booking = _get_existing_booking(
                db, user_id, idempotency_key, event_id, tickets
            )

            if existing_booking:
                return existing_booking

        raise

    except Exception:
        db.rollback()
        raise



def cancel_booking(db: Session, user_id: int, booking_id: int):
    try:
        payment = db.scalar(
            select(Payment)
            .where(Payment.booking_id == booking_id)
            .with_for_update()
        )

        booking = db.scalar(
            select(Booking)
            .where(Booking.id == booking_id)
            .with_for_update()
        )

        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        if booking.user_id != user_id:
            raise HTTPException(
                status_code=403,
                detail="You cannot cancel another user's booking",
            )

        if booking.status == "cancelled":
            raise HTTPException(
                status_code=409,
                detail="Booking is already cancelled",
            )

        event = db.scalar(
            select(Event)
            .where(Event.id == booking.event_id)
            .with_for_update()
        )

        if not event:
            raise HTTPException(status_code=404, detail="Event not found")

        if _as_utc(event.event_datetime) <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=409,
                detail="Cancellation is not allowed after the event starts",
            )

        booking.status = "cancelled"
        event.available_seats += booking.tickets

        if payment and payment.status == "pending":
            payment.status = "cancelled"

        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise
