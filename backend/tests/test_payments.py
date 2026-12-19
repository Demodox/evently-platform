
from decimal import Decimal
from app.models.event import Event


def checkout(client, event, user_token, key="checkout-key-001", tickets=2):
    return client.post(
        f"/api/events/{event.id}/checkout",
        json={"tickets": tickets},
        headers={
            "Authorization": f"Bearer {user_token}",
            "Idempotency-Key": key,
        },
    )


def test_checkout_creates_pending_booking_and_payment(
    client, event, user_token, db_session
):
    response = checkout(client, event, user_token)

    assert response.status_code == 200

    data = response.json()
    assert data["booking"]["status"] == "pending"
    assert data["booking"]["tickets"] == 2
    assert data["booking"]["total_price"] == "1000.00"
    assert data["payment"]["status"] == "pending"
    assert data["payment"]["provider"] == "mock"
    assert data["payment"]["amount"] == "1000.00"

    db_session.refresh(event)
    assert event.available_seats == 8


def test_successful_payment_confirms_booking(
    client, event, user_token, db_session
):
    response = checkout(client, event, user_token)
    payment_id = response.json()["payment"]["id"]

    payment_response = client.post(
        f"/api/payments/{payment_id}/process",
        json={"outcome": "success"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert payment_response.status_code == 200
    assert payment_response.json()["status"] == "succeeded"
    assert payment_response.json()["transaction_reference"].startswith("MOCK-")

    booking_id = response.json()["booking"]["id"]
    from app.models import Booking, Payment

    booking = db_session.get(Booking, booking_id)
    payment = db_session.get(Payment, payment_id)

    assert booking.status == "confirmed"
    assert payment.status == "succeeded"

    db_session.refresh(event)
    assert event.available_seats == 8


def test_failed_payment_cancels_booking_and_restores_seats(
    client, event, user_token, db_session
):
    response = checkout(client, event, user_token)
    payment_id = response.json()["payment"]["id"]
    booking_id = response.json()["booking"]["id"]

    payment_response = client.post(
        f"/api/payments/{payment_id}/process",
        json={"outcome": "failure"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert payment_response.status_code == 200
    assert payment_response.json()["status"] == "failed"

    from app.models import Booking

    booking = db_session.get(Booking, booking_id)
    assert booking.status == "cancelled"

    db_session.refresh(event)
    assert event.available_seats == 10


def test_repeated_failed_payment_does_not_restore_seats_twice(
    client, event, user_token, db_session
):
    response = checkout(client, event, user_token)
    payment_id = response.json()["payment"]["id"]

    url = f"/api/payments/{payment_id}/process"
    headers = {"Authorization": f"Bearer {user_token}"}
    payload = {"outcome": "failure"}

    first = client.post(url, json=payload, headers=headers)
    second = client.post(url, json=payload, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["status"] == "failed"

    db_session.refresh(event)
    assert event.available_seats == 10


def test_repeated_successful_payment_is_idempotent(
    client, event, user_token, db_session
):
    response = checkout(client, event, user_token)
    payment_id = response.json()["payment"]["id"]

    url = f"/api/payments/{payment_id}/process"
    headers = {"Authorization": f"Bearer {user_token}"}
    payload = {"outcome": "success"}

    first = client.post(url, json=payload, headers=headers)
    second = client.post(url, json=payload, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["status"] == "succeeded"

    assert (
        first.json()["transaction_reference"]
        == second.json()["transaction_reference"]
    )

    db_session.refresh(event)
    assert event.available_seats == 8


def test_user_cannot_process_another_users_payment(
    client, event, user_token, admin_token
):
    response = checkout(client, event, user_token)
    payment_id = response.json()["payment"]["id"]

    payment_response = client.post(
        f"/api/payments/{payment_id}/process",
        json={"outcome": "success"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert payment_response.status_code == 404


def test_invalid_payment_outcome_is_rejected(
    client, event, user_token
):
    response = checkout(client, event, user_token)
    payment_id = response.json()["payment"]["id"]

    payment_response = client.post(
        f"/api/payments/{payment_id}/process",
        json={"outcome": "unknown"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert payment_response.status_code == 422

def test_cancelling_pending_checkout_cancels_payment_and_restores_seats(
    client, user_token, event, db_session
):
    from app.models.payment import Payment

    headers = {
        "Authorization": f"Bearer {user_token}",
        "Idempotency-Key": "cancel-pending-checkout-001",
    }

    checkout = client.post(
        f"/api/events/{event.id}/checkout",
        json={"tickets": 2},
        headers=headers,
    )

    assert checkout.status_code == 200
    data = checkout.json()

    booking_id = data["booking"]["id"]
    payment_id = data["payment"]["id"]

    cancellation = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert cancellation.status_code == 200
    assert cancellation.json()["status"] == "cancelled"

    payment = db_session.get(Payment, payment_id)
    assert payment.status == "cancelled"

    event_after = db_session.get(Event, event.id)
    assert event_after.available_seats == 10

    process_response = client.post(
        f"/api/payments/{payment_id}/process",
        json={"outcome": "success"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert process_response.status_code == 409

def test_cancelled_payment_cannot_be_processed(
    client, user_token, event
):
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Idempotency-Key": "cancelled-payment-test-001",
    }

    checkout = client.post(
        f"/api/events/{event.id}/checkout",
        json={"tickets": 2},
        headers=headers,
    )

    assert checkout.status_code == 200

    data = checkout.json()
    booking_id = data["booking"]["id"]
    payment_id = data["payment"]["id"]

    cancellation = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert cancellation.status_code == 200

    payment_response = client.post(
        f"/api/payments/{payment_id}/process",
        json={"outcome": "success"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert payment_response.status_code == 409