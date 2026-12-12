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
