def test_admin_can_create_event(client, admin_token):
    response = client.post("/api/events", headers={"Authorization": f"Bearer {admin_token}"}, json={
        "event_code": "NEW-01", "name": "Tech Conference", "venue": "Convention Hall",
        "category": "conference", "event_datetime": "2030-06-01T10:00:00Z",
        "ticket_price": "999.00", "total_seats": 100, "available_seats": 100
    })
    assert response.status_code == 201
    assert response.json()["event_code"] == "NEW-01"

def test_normal_user_cannot_create_event(client, user_token):
    response = client.post("/api/events", headers={"Authorization": f"Bearer {user_token}"}, json={
        "event_code": "NEW-01", "name": "Tech Conference", "venue": "Convention Hall",
        "category": "conference", "event_datetime": "2030-06-01T10:00:00Z",
        "ticket_price": "999.00", "total_seats": 100, "available_seats": 100
    })
    assert response.status_code == 403

def test_duplicate_event_code_rejected(client, admin_token):
    payload = {"event_code": "DUP-01", "name": "Event One", "venue": "Hall", "category": "concert",
               "event_datetime": "2030-06-01T10:00:00Z", "ticket_price": "100.00",
               "total_seats": 20, "available_seats": 20}
    headers = {"Authorization": f"Bearer {admin_token}"}
    assert client.post("/api/events", headers=headers, json=payload).status_code == 201
    payload["name"] = "Event Two"
    assert client.post("/api/events", headers=headers, json=payload).status_code == 409

def test_public_event_list_returns_upcoming_event(client, event):
    response = client.get("/api/events")
    assert response.status_code == 200
    assert any(item["event_code"] == "EVT-001" for item in response.json())

def create_test_event(client, admin_token, **overrides):
    payload = {
        "event_code": "SEARCH-01",
        "name": "Python Tech Conference",
        "venue": "Kolkata Convention Hall",
        "category": "conference",
        "event_datetime": "2030-06-01T10:00:00Z",
        "ticket_price": "999.00",
        "total_seats": 100,
        "available_seats": 100
    }
    payload.update(overrides)

    return client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload
    )


def test_search_events_by_name(client, admin_token):
    create_test_event(client, admin_token)

    response = client.get(
        "/api/events/search",
        params={"name": "Python"}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "SEARCH-01" for e in response.json())


def test_search_events_by_venue(client, admin_token):
    create_test_event(client, admin_token)

    response = client.get(
        "/api/events/search",
        params={"venue": "Kolkata"}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "SEARCH-01" for e in response.json())


def test_search_events_by_category(client, admin_token):
    create_test_event(client, admin_token)

    response = client.get(
        "/api/events/search",
        params={"category": "conference"}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "SEARCH-01" for e in response.json())


def test_search_events_by_minimum_price(client, admin_token):
    create_test_event(client, admin_token)

    response = client.get(
        "/api/events/search",
        params={"min_price": 500}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "SEARCH-01" for e in response.json())


def test_search_events_by_maximum_price(client, admin_token):
    create_test_event(client, admin_token)

    response = client.get(
        "/api/events/search",
        params={"max_price": 1000}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "SEARCH-01" for e in response.json())


def test_search_events_with_combined_filters(client, admin_token):
    create_test_event(client, admin_token)

    response = client.get(
        "/api/events/search",
        params={
            "name": "Python",
            "venue": "Kolkata",
            "category": "conference",
            "min_price": 500,
            "max_price": 1000
        }
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "SEARCH-01" for e in response.json())

def test_search_events_by_start_date(client, admin_token):
    create_test_event(
        client, admin_token,
        event_code="DATE-01",
        event_datetime="2030-06-15T10:00:00Z"
    )

    response = client.get(
        "/api/events/search",
        params={"start_date": "2030-06-10T00:00:00Z"}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "DATE-01" for e in response.json())


def test_search_events_by_end_date(client, admin_token):
    create_test_event(
        client, admin_token,
        event_code="DATE-02",
        event_datetime="2030-06-15T10:00:00Z"
    )

    response = client.get(
        "/api/events/search",
        params={"end_date": "2030-06-20T00:00:00Z"}
    )

    assert response.status_code == 200
    assert any(e["event_code"] == "DATE-02" for e in response.json())


def test_search_events_excludes_events_outside_date_range(client, admin_token):
    create_test_event(
        client, admin_token,
        event_code="DATE-03",
        event_datetime="2030-06-15T10:00:00Z"
    )

    response = client.get(
        "/api/events/search",
        params={
            "start_date": "2030-07-01T00:00:00Z",
            "end_date": "2030-07-10T00:00:00Z"
        }
    )

    assert response.status_code == 200
    assert all(e["event_code"] != "DATE-03" for e in response.json())



def test_admin_can_update_event(client, admin_token):
    created = create_test_event(client, admin_token, event_code="UPDATE-01")
    event_id = created.json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Updated Conference"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Conference"


def test_update_nonexistent_event_returns_404(client, admin_token):
    response = client.put(
        "/api/events/99999",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Updated Conference"}
    )

    assert response.status_code == 404


def test_update_event_with_duplicate_code_rejected(client, admin_token):
    first = create_test_event(
        client, admin_token, event_code="UPDATE-02"
    )
    second = create_test_event(
        client, admin_token, event_code="UPDATE-03"
    )

    second_id = second.json()["id"]

    response = client.put(
        f"/api/events/{second_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"event_code": "UPDATE-02"}
    )

    assert response.status_code == 409


def test_update_total_seats_preserves_booked_seats(client, admin_token):
    created = create_test_event(
        client, admin_token,
        event_code="UPDATE-04",
        total_seats=100,
        available_seats=70
    )
    event_id = created.json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"total_seats": 120}
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 120
    assert response.json()["available_seats"] == 90


def test_update_total_seats_cannot_go_below_booked_seats(client, admin_token):
    created = create_test_event(
        client, admin_token,
        event_code="UPDATE-05",
        total_seats=100,
        available_seats=70
    )
    event_id = created.json()["id"]

    response = client.put(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"total_seats": 20}
    )

    assert response.status_code == 409

def test_admin_can_delete_event_without_bookings(client, admin_token):
    created = create_test_event(
        client, admin_token, event_code="DELETE-01"
    )
    event_id = created.json()["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 204


def test_delete_nonexistent_event_returns_404(client, admin_token):
    response = client.delete(
        "/api/events/99999",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 404


def test_cannot_delete_event_with_booking_history(
    client, admin_token, user_token
):
    created = create_test_event(
        client, admin_token, event_code="DELETE-02"
    )
    event_id = created.json()["id"]

    booking = client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 2}
    )
    assert booking.status_code == 201

    response = client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 409


def test_admin_can_add_seats(client, admin_token):
    created = create_test_event(
        client, admin_token,
        event_code="SEATS-01",
        total_seats=100,
        available_seats=70
    )
    event_id = created.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 20}
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 120
    assert response.json()["available_seats"] == 90


def test_normal_user_cannot_add_seats(client, user_token, admin_token):
    created = create_test_event(
        client, admin_token, event_code="SEATS-02"
    )
    event_id = created.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"seats": 10}
    )

    assert response.status_code == 403


def test_add_seats_to_nonexistent_event_returns_404(client, admin_token):
    response = client.post(
        "/api/events/99999/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 10}
    )

    assert response.status_code == 404