
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from fastapi import HTTPException
from sqlalchemy import select, func

from app.models.booking import Booking
from app.models.event import Event
from app.services.booking_service import book_tickets, cancel_booking
from sqlalchemy import select, func


def run_concurrently(session_factory, operation):
    barrier = Barrier(2)

    def worker():
        with session_factory() as db:
            barrier.wait(timeout=10)

            try:
                operation(db)
                return 200
            except HTTPException as exc:
                return exc.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(worker),
            executor.submit(worker),
        ]

        return [future.result(timeout=30) for future in futures]


def test_concurrent_booking_does_not_oversell(
    pg_session_factory,
    pg_create_scenario,
    pg_cleanup,
):
    user_ids, event_id = pg_create_scenario(
        available_seats=5,
        user_count=2,
    )

    pg_cleanup(user_ids, event_id)

    def booking_operation(db, user_id, tickets):
        return book_tickets(db, user_id, event_id, tickets)

    barrier = Barrier(2)

    def worker(user_id, tickets):
        with pg_session_factory() as db:
            barrier.wait(timeout=10)

            try:
                booking_operation(db, user_id, tickets)
                return 201
            except HTTPException as exc:
                return exc.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(worker, user_ids[0], 4),
            executor.submit(worker, user_ids[1], 3),
        ]

        outcomes = [future.result(timeout=30) for future in futures]

    assert sorted(outcomes) == [201, 409]

    with pg_session_factory() as db:
        event = db.get(Event, event_id)

        booking_count = db.scalar(
            select(func.count())
            .select_from(Booking)
            .where(Booking.event_id == event_id)
        )

        booking = db.scalar(
            select(Booking).where(Booking.event_id == event_id)
        )

        assert booking_count == 1
        assert event.available_seats == 5 - booking.tickets


def test_concurrent_cancellation_restores_seats_once(
    pg_session_factory,
    pg_create_scenario,
    pg_cleanup,
):
    user_ids, event_id = pg_create_scenario(
        available_seats=10,
        user_count=1,
    )

    user_id = user_ids[0]
    pg_cleanup(user_ids, event_id)

    with pg_session_factory() as db:
        booking = book_tickets(db, user_id, event_id, 3)
        booking_id = booking.id

    outcomes = run_concurrently(
        pg_session_factory,
        lambda db: cancel_booking(db, user_id, booking_id),
    )

    assert sorted(outcomes) == [200, 409]

    with pg_session_factory() as db:
        event = db.get(Event, event_id)
        booking = db.get(Booking, booking_id)

        assert booking.status == "cancelled"
        assert event.available_seats == 10


def test_concurrent_idempotent_booking_creates_only_one_booking(
    pg_session_factory,
    pg_create_scenario,
    pg_cleanup,
):
    user_ids, event_id = pg_create_scenario(
        available_seats=2,
        user_count=1,
    )

    user_id = user_ids[0]
    pg_cleanup(user_ids, event_id)

    idempotency_key = "concurrent-booking-001"
    barrier = Barrier(2)

    def worker():
        with pg_session_factory() as db:
            barrier.wait(timeout=10)

            try:
                booking = book_tickets(
                    db,
                    user_id,
                    event_id,
                    2,
                    idempotency_key,
                )
                return ("success", booking.id)

            except HTTPException as exc:
                return ("error", exc.status_code)

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(worker),
            executor.submit(worker),
        ]

        outcomes = [
            future.result(timeout=30)
            for future in futures
        ]

    # Both requests should return successfully.
    assert all(result[0] == "success" for result in outcomes)

    # Both requests must return the same booking ID.
    booking_ids = [result[1] for result in outcomes]
    assert booking_ids[0] == booking_ids[1]

    with pg_session_factory() as db:
        event = db.get(Event, event_id)

        bookings = db.scalars(
            select(Booking).where(
                Booking.user_id == user_id,
                Booking.idempotency_key == idempotency_key,
            )
        ).all()

        assert len(bookings) == 1
        assert bookings[0].tickets == 2
        assert event.available_seats == 0
