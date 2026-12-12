import pytest
from fastapi.testclient import TestClient

from api import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(db_path=tmp_path / "test.db")

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def account():
    return {
        "username": "testuser",
        "email": "testuser@example.test",
        "password": "TestPassword123!",
    }


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_account(client, account):
    response = client.post("/auth/register", json=account)

    assert response.status_code == 201
    assert response.json()["user_id"] > 0
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_duplicate_registration(client, account):
    client.post("/auth/register", json=account)
    response = client.post("/auth/register", json=account)

    assert response.status_code == 409


def test_valid_login(client, account):
    client.post("/auth/register", json=account)

    response = client.post(
        "/auth/login",
        json={
            "username": account["username"],
            "password": account["password"],
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Credentials validated."


def test_invalid_login(client, account):
    client.post("/auth/register", json=account)

    response = client.post(
        "/auth/login",
        json={
            "username": account["username"],
            "password": "incorrect",
        },
    )

    assert response.status_code == 401


def test_invalid_registration(client, account):
    account["password"] = "short"

    response = client.post("/auth/register", json=account)

    assert response.status_code == 422



def login_headers(client, account):
    client.post("/auth/register", json=account)

    response = client.post(
        "/auth/login",
        json={
            "username": account["username"],
            "password": account["password"],
        },
    )

    assert response.status_code == 200

    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


def test_login_issues_token(client, account):
    client.post("/auth/register", json=account)

    response = client.post(
        "/auth/login",
        json={
            "username": account["username"],
            "password": account["password"],
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"
    assert response.json()["expires_in"] == 3600


def test_protected_endpoint(client, account):
    headers = login_headers(client, account)
    response = client.get("/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["user_id"] > 0


def test_missing_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_logout_revokes_token(client, account):
    headers = login_headers(client, account)

    response = client.post("/auth/logout", headers=headers)
    assert response.status_code == 200

    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 401


def test_get_my_profile(client, account):
    headers = login_headers(client, account)
    response = client.get("/users/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["username"] == account["username"]
    assert response.json()["email"] == account["email"]
    assert "password_hash" not in response.json()


def test_update_bio(client, account):
    headers = login_headers(client, account)

    response = client.patch(
        "/users/me",
        headers=headers,
        json={"bio": "Software engineer in training."},
    )

    assert response.status_code == 200
    assert response.json()["bio"] == "Software engineer in training."

    profile = client.get("/users/me", headers=headers)
    assert profile.json()["bio"] == "Software engineer in training."


def test_invalid_bio_length(client, account):
    headers = login_headers(client, account)

    response = client.patch(
        "/users/me",
        headers=headers,
        json={"bio": "a" * 161},
    )

    assert response.status_code == 422


def test_public_profile(client, account):
    headers = login_headers(client, account)

    second_account = {
        "username": "seconduser",
        "email": "second@example.test",
        "password": "ExamplePassword123!",
    }

    client.post("/auth/register", json=second_account)

    response = client.get(
        "/users/seconduser",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["username"] == "seconduser"
    assert "email" not in response.json()
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_profile_not_found(client, account):
    headers = login_headers(client, account)

    response = client.get(
        "/users/nonexistent",
        headers=headers,
    )

    assert response.status_code == 404


def test_unauthenticated_profile_access(client):
    assert client.get("/users/me").status_code == 401

    response = client.patch(
        "/users/me",
        json={"bio": "Unauthorized update"},
    )

    assert response.status_code == 401
