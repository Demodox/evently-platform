def test_register_user(client):
    response = client.post("/api/auth/register", json={
        "name": "New User", "email": "new@example.com", "password": "Password123!"
    })
    assert response.status_code == 201
    assert response.json()["email"] == "new@example.com"
    assert "hashed_password" not in response.json()

def test_duplicate_email_rejected(client):
    payload = {"name": "New User", "email": "same@example.com", "password": "Password123!"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409

def test_login_returns_bearer_token(client, user):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "user@example.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert "access_token" in response.json()


def test_wrong_password_rejected(client, user):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "user@example.com",
            "password": "wrong-password"
        }
    )

    assert response.status_code == 401