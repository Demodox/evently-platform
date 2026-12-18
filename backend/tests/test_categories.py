
from datetime import datetime, timedelta, timezone


def create_category(client, admin_token, name):
    return client.post(
        "/api/categories",
        json={"name": name},
        headers={"Authorization": f"Bearer {admin_token}"},
    )


def test_anyone_can_list_categories(client):
    response = client.get("/api/categories")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_admin_can_create_category(client, admin_token):
    response = create_category(client, admin_token, "Entertainment")

    assert response.status_code == 201
    assert response.json()["name"] == "Entertainment"
    assert "id" in response.json()


def test_duplicate_category_rejected(client, admin_token):
    create_category(client, admin_token, "Comedy")

    response = create_category(client, admin_token, "Comedy")

    assert response.status_code == 409


def test_normal_user_cannot_create_category(client, user_token):
    response = client.post(
        "/api/categories",
        json={"name": "Music"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403


def test_admin_can_delete_unused_category(client, admin_token):
    created = create_category(client, admin_token, "Temporary")
    category_id = created.json()["id"]

    response = client.delete(
        f"/api/categories/{category_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 204


def test_cannot_delete_category_used_by_event(client, admin_token):
    created = create_category(client, admin_token, "Comedy")
    category_id = created.json()["id"]

    event_response = client.post(
        "/api/events",
        json={
            "event_code": "CAT-001",
            "name": "Comedy Night",
            "venue": "Kolkata",
            "category": "Comedy",
            "event_datetime": (
                datetime.now(timezone.utc) + timedelta(days=10)
            ).isoformat(),
            "ticket_price": "500.00",
            "total_seats": 50,
            "available_seats": 50,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert event_response.status_code == 201

    response = client.delete(
        f"/api/categories/{category_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 409


def test_delete_nonexistent_category_returns_404(client, admin_token):
    response = client.delete(
        "/api/categories/999999",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 404
