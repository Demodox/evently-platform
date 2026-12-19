from datetime import datetime, timedelta, timezone
from decimal import Decimal
from app.models.booking import Booking
from app.models.event import Event

def test_successful_booking_reduces_seats_and_records_price(client, user_token, event, db_session):
    response = client.post(f"/api/events/{event.id}/book", headers={"Authorization": f"Bearer {user_token}"}, json={"tickets": 2})
    assert response.status_code == 201
    assert response.json()["total_price"] == "1000.00"
    db_session.refresh(event)
    assert event.available_seats == 8

def test_booking_more_than_available_rejected_without_seat_change(client, user_token, event, db_session):
    response = client.post(f"/api/events/{event.id}/book", headers={"Authorization": f"Bearer {user_token}"}, json={"tickets": 11})
    assert response.status_code == 409
    db_session.refresh(event)
    assert event.available_seats == 10

def test_zero_tickets_rejected(client, user_token, event):
    response = client.post(f"/api/events/{event.id}/book", headers={"Authorization": f"Bearer {user_token}"}, json={"tickets": 0})
    assert response.status_code == 422

def test_past_event_cannot_be_booked(client, user_token, db_session):
    past = Event(event_code="PAST-1", name="Past", venue="Hall", category="concert",
                 event_datetime=datetime.now(timezone.utc)-timedelta(days=1),
                 ticket_price=Decimal("10"), total_seats=5, available_seats=5)
    db_session.add(past); db_session.commit(); db_session.refresh(past)
    response = client.post(f"/api/events/{past.id}/book", headers={"Authorization": f"Bearer {user_token}"}, json={"tickets": 1})
    assert response.status_code == 409
    db_session.refresh(past)
    assert past.available_seats == 5

def test_user_can_cancel_own_booking_and_restore_seats(client, user_token, event, db_session):
    booked = client.post(f"/api/events/{event.id}/book", headers={"Authorization": f"Bearer {user_token}"}, json={"tickets": 3})
    booking_id = booked.json()["id"]
    response = client.post(f"/api/bookings/{booking_id}/cancel", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    db_session.refresh(event)
    assert event.available_seats == 10

def test_booking_cannot_be_cancelled_twice(client, user_token, event):
    headers = {"Authorization": f"Bearer {user_token}"}
    booking = client.post(f"/api/events/{event.id}/book", headers=headers, json={"tickets": 1}).json()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers).status_code == 200
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers).status_code == 409

def test_user_cannot_cancel_another_users_booking(client, user_token, event, db_session):
    from app.models.user import User
    from app.core.security import hash_password
    other = User(name="Other", email="other@example.com", hashed_password=hash_password("Password123!"), role="user")
    db_session.add(other); db_session.commit(); db_session.refresh(other)
    booking = Booking(user_id=other.id, event_id=event.id, tickets=1, total_price=Decimal("500"), status="confirmed")
    event.available_seats -= 1
    db_session.add(booking); db_session.commit(); db_session.refresh(booking)
    response = client.post(f"/api/bookings/{booking.id}/cancel", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 403

def test_booking_nonexistent_event_returns_404(client, user_token):
    response = client.post(
        "/api/events/99999/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 1}
    )
    assert response.status_code == 404

def test_negative_tickets_rejected(client, user_token, event):
    response = client.post(
        f"/api/events/{event.id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": -5}
    )
    assert response.status_code == 422

def test_cancel_nonexistent_booking_returns_404(client, user_token):
    response = client.post(
        "/api/bookings/99999/cancel",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 404

def test_cannot_cancel_booking_after_event_starts(
    client, user_token, event, db_session
):
    headers = {"Authorization": f"Bearer {user_token}"}

    # First, create a valid booking.
    booking_response = client.post(
        f"/api/events/{event.id}/book",
        headers=headers,
        json={"tickets": 1}
    )
    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    # Change the event date to the past.
    event.event_datetime = datetime.now(timezone.utc) - timedelta(days=1)
    db_session.commit()

    # Cancellation should now be rejected.
    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers
    )
    assert response.status_code == 409

    db_session.refresh(event)
    booking = db_session.get(Booking, booking_id)

    assert booking.status == "confirmed"
    assert event.available_seats == 9


def test_idempotent_booking_retry_returns_existing_booking(
    client, user_token, event, db_session
):
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Idempotency-Key": "booking-request-001",
    }

    # First request creates the booking.
    first_response = client.post(
        f"/api/events/{event.id}/book",
        headers=headers,
        json={"tickets": 2},
    )

    assert first_response.status_code == 201
    first_booking = first_response.json()

    # Retry with the same key and same details.
    retry_response = client.post(
        f"/api/events/{event.id}/book",
        headers=headers,
        json={"tickets": 2},
    )

    assert retry_response.status_code == 201

    # Both responses must refer to the same booking.
    assert retry_response.json()["id"] == first_booking["id"]

    # Only two seats should have been deducted.
    db_session.refresh(event)
    assert event.available_seats == 8

    # Exactly one booking should exist for this key.
    booking_count = db_session.query(Booking).filter_by(
        event_id=event.id,
        idempotency_key="booking-request-001",
    ).count()

    assert booking_count == 1


def test_idempotency_key_reuse_with_different_details_returns_409(
    client, user_token, event, db_session
):
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Idempotency-Key": "booking-request-002",
    }

    # First request books two tickets.
    first_response = client.post(
        f"/api/events/{event.id}/book",
        headers=headers,
        json={"tickets": 2},
    )

    assert first_response.status_code == 201

    # Reuse the same key but request three tickets.
    second_response = client.post(
        f"/api/events/{event.id}/book",
        headers=headers,
        json={"tickets": 3},
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == (
        "Idempotency key already used with different booking details"
    )

    # The second request must not deduct additional seats.
    db_session.refresh(event)
    assert event.available_seats == 8

    booking_count = db_session.query(Booking).filter_by(
        event_id=event.id,
        idempotency_key="booking-request-002",
    ).count()

    assert booking_count == 1
