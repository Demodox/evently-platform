
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event
from app.models.payment import Payment


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _get_existing_checkout(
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

    if booking is None:
        return None

    if booking.event_id != event_id or booking.tickets != tickets:
        raise HTTPException(
            status_code=409,
            detail="Idempotency key was already used with different booking details",
        )

    payment = db.scalar(
        select(Payment).where(Payment.booking_id == booking.id)
    )

    if payment is None:
        raise HTTPException(
            status_code=409,
            detail="An existing booking has no associated payment",
        )

    return booking, payment


def create_checkout(
    db: Session,
    user_id: int,
    event_id: int,
    tickets: int,
    idempotency_key: str,
):
    if tickets < 1:
        raise HTTPException(
            status_code=400,
            detail="At least one ticket must be booked",
        )

    idempotency_key = idempotency_key.strip()

    if not idempotency_key or len(idempotency_key) > 255:
        raise HTTPException(
            status_code=400,
            detail="Invalid idempotency key",
        )

    existing = _get_existing_checkout(
        db, user_id, idempotency_key, event_id, tickets
    )

    if existing:
        return existing

    try:
        event = db.scalar(
            select(Event)
            .where(Event.id == event_id)
            .with_for_update()
        )

        if event is None:
            raise HTTPException(status_code=404, detail="Event not found")

        existing = _get_existing_checkout(
            db, user_id, idempotency_key, event_id, tickets
        )

        if existing:
            return existing

        if _as_utc(event.event_datetime) <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=400,
                detail="Cannot book tickets for an event that has already started",
            )

        if event.available_seats < tickets:
            raise HTTPException(
                status_code=400,
                detail="Not enough seats available",
            )

        total_price = event.ticket_price * tickets
        event.available_seats -= tickets

        booking = Booking(
            user_id=user_id,
            event_id=event.id,
            tickets=tickets,
            total_price=total_price,
            idempotency_key=idempotency_key,
            status="pending",
        )

        db.add(booking)
        db.flush()

        payment = Payment(
            booking_id=booking.id,
            amount=total_price,
            currency="INR",
            provider="mock",
            status="pending",
        )

        db.add(payment)
        db.commit()

        db.refresh(booking)
        db.refresh(payment)

        return booking, payment

    except IntegrityError:
        db.rollback()

        existing = _get_existing_checkout(
            db, user_id, idempotency_key, event_id, tickets
        )

        if existing:
            return existing

        raise HTTPException(
            status_code=409,
            detail="Checkout could not be created because of a conflicting request",
        )

    except Exception:
        db.rollback()
        raise


def process_mock_payment(
    db: Session,
    user_id: int,
    payment_id: int,
    outcome: str,
):
    if outcome not in {"success", "failure"}:
        raise HTTPException(
            status_code=400,
            detail="Outcome must be success or failure",
        )

    try:
        payment = db.scalar(
            select(Payment)
            .where(Payment.id == payment_id)
            .with_for_update()
        )

        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found")

        booking = db.scalar(
            select(Booking)
            .where(Booking.id == payment.booking_id)
            .with_for_update()
        )

        if booking is None or booking.user_id != user_id:
            raise HTTPException(status_code=404, detail="Payment not found")

        if payment.status in {"succeeded", "failed"}:
            expected_status = (
                "succeeded" if outcome == "success" else "failed"
            )

            if payment.status == expected_status:
                return payment

            raise HTTPException(
                status_code=409,
                detail="Payment has already been processed with a different outcome",
            )

        if payment.status != "pending" or booking.status != "pending":
            raise HTTPException(
                status_code=409,
                detail="Booking or payment is no longer pending",
            )

        if outcome == "success":
            payment.status = "succeeded"
            payment.transaction_reference = f"MOCK-{uuid4().hex}"
            booking.status = "confirmed"

        else:
            event = db.scalar(
                select(Event)
                .where(Event.id == booking.event_id)
                .with_for_update()
            )

            if event is None:
                raise HTTPException(status_code=404, detail="Event not found")

            payment.status = "failed"
            booking.status = "cancelled"
            event.available_seats += booking.tickets

        db.commit()
        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise
