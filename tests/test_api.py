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




def test_create_post(client, account):
    headers = login_headers(client, account)

    response = client.post(
        "/posts",
        headers=headers,
        json={"body": "My first API post!"},
    )

    assert response.status_code == 201
    assert response.json()["body"] == "My first API post!"
    assert response.json()["id"] > 0
    assert response.json()["user_id"] > 0


def test_get_my_posts(client, account):
    headers = login_headers(client, account)

    client.post(
        "/posts",
        headers=headers,
        json={"body": "Testing post retrieval."},
    )

    response = client.get("/posts/me", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["body"] == "Testing post retrieval."


def test_empty_posts(client, account):
    headers = login_headers(client, account)

    response = client.get("/posts/me", headers=headers)

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_post(client, account):
    headers = login_headers(client, account)

    for body in ["", "   ", "a" * 281]:
        response = client.post(
            "/posts",
            headers=headers,
            json={"body": body},
        )

        assert response.status_code == 422


def test_get_other_user_posts(client, account):
    headers = login_headers(client, account)

    second_account = {
        "username": "seconduser",
        "email": "second@example.test",
        "password": "ExamplePassword123!",
    }

    second_headers = login_headers(client, second_account)

    client.post(
        "/posts",
        headers=second_headers,
        json={"body": "Another user's post."},
    )

    response = client.get(
        "/posts/seconduser",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["body"] == "Another user's post."


def test_posts_user_not_found(client, account):
    headers = login_headers(client, account)

    response = client.get(
        "/posts/nonexistent",
        headers=headers,
    )

    assert response.status_code == 404


def test_feed_contains_own_posts(client, account):
    headers = login_headers(client, account)

    client.post(
        "/posts",
        headers=headers,
        json={"body": "Hello, feed!"},
    )

    response = client.get("/feed", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["body"] == "Hello, feed!"
    assert response.json()[0]["username"] == account["username"]


def test_unauthenticated_post_access(client):
    assert client.get("/posts/me").status_code == 401
    assert client.get("/feed").status_code == 401

    response = client.post(
        "/posts",
        json={"body": "Unauthorized post"},
    )

    assert response.status_code == 401



@pytest.fixture
def second_account():
    return {
        "username": "seconduser",
        "email": "second@example.test",
        "password": "ExamplePassword123!",
    }


def test_follow_user(client, account, second_account):
    headers = login_headers(client, account)
    client.post("/auth/register", json=second_account)

    response = client.post(
        "/users/seconduser/follow",
        headers=headers,
    )

    assert response.status_code == 200

    following = client.get("/users/me/following", headers=headers)

    assert following.json() == [{"username": "seconduser"}]


def test_unfollow_user(client, account, second_account):
    headers = login_headers(client, account)
    client.post("/auth/register", json=second_account)

    client.post("/users/seconduser/follow", headers=headers)

    response = client.delete(
        "/users/seconduser/follow",
        headers=headers,
    )

    assert response.status_code == 200

    following = client.get("/users/me/following", headers=headers)

    assert following.json() == []


def test_duplicate_follow(client, account, second_account):
    headers = login_headers(client, account)
    client.post("/auth/register", json=second_account)

    for _ in range(2):
        response = client.post(
            "/users/seconduser/follow",
            headers=headers,
        )

        assert response.status_code == 200

    following = client.get("/users/me/following", headers=headers)

    assert len(following.json()) == 1


def test_self_follow(client, account):
    headers = login_headers(client, account)

    response = client.post(
        "/users/testuser/follow",
        headers=headers,
    )

    assert response.status_code == 400


def test_follow_nonexistent_user(client, account):
    headers = login_headers(client, account)

    response = client.post(
        "/users/nonexistent/follow",
        headers=headers,
    )

    assert response.status_code == 404


def test_get_followers(client, account, second_account):
    headers = login_headers(client, account)
    second_headers = login_headers(client, second_account)

    client.post(
        "/users/seconduser/follow",
        headers=headers,
    )

    response = client.get(
        "/users/me/followers",
        headers=second_headers,
    )

    assert response.status_code == 200
    assert response.json() == [{"username": "testuser"}]


def test_personalized_feed(client, account, second_account):
    headers = login_headers(client, account)
    second_headers = login_headers(client, second_account)

    client.post(
        "/posts",
        headers=second_headers,
        json={"body": "A post from seconduser."},
    )

    response = client.get("/feed", headers=headers)
    assert response.json() == []

    client.post("/users/seconduser/follow", headers=headers)

    response = client.get("/feed", headers=headers)

    assert len(response.json()) == 1
    assert response.json()[0]["username"] == "seconduser"

    client.delete("/users/seconduser/follow", headers=headers)

    response = client.get("/feed", headers=headers)
    assert response.json() == []


def test_unauthenticated_relationship_access(client):
    assert client.get("/users/me/followers").status_code == 401
    assert client.get("/users/me/following").status_code == 401
    assert client.post("/users/testuser/follow").status_code == 401
    assert client.delete("/users/testuser/follow").status_code == 401


def test_registration_service_validation_error(
    client, account, monkeypatch
):
    def reject_registration(*args, **kwargs):
        raise ValueError("Invalid registration.")

    monkeypatch.setattr(
        "services.register", reject_registration
    )

    response = client.post(
        "/auth/register", json=account
    )

    assert response.status_code == 422


def test_missing_authenticated_profile(
    client, account, monkeypatch
):
    headers = login_headers(client, account)

    monkeypatch.setattr(
        "services.profile",
        lambda *args, **kwargs: None,
    )

    response = client.get(
        "/users/me", headers=headers
    )

    assert response.status_code == 404


def test_unfollow_nonexistent_user(client, account):
    headers = login_headers(client, account)

    response = client.delete(
        "/users/nonexistent/follow",
        headers=headers,
    )

    assert response.status_code == 404