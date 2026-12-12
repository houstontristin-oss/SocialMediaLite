"""Regression tests for service validation and password handling."""

import pytest

import services
from database import initialize, verify_password


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "validation.db"
    initialize(path)
    return path


@pytest.mark.parametrize(
    ("username", "email", "password"),
    [
        ("ab", "valid@example.test", "TestPassword123!"),
        ("validuser", "invalid-email", "TestPassword123!"),
        ("validuser", "valid@example.test", "short"),
        ("validuser", "valid@example.test", "x" * 129),
    ],
)
def test_invalid_registration(
    database_path, username, email, password
):
    with pytest.raises(ValueError):
        services.register(
            username,
            email,
            password,
            database_path,
        )


def test_excessive_bio_length(database_path):
    user_id = services.register(
        "testuser",
        "testuser@example.test",
        "TestPassword123!",
        database_path,
    )

    with pytest.raises(ValueError):
        services.update_bio(
            user_id, "x" * 161, database_path
        )


@pytest.mark.parametrize(
    "encoded",
    [
        "unsupported$600000$abcd$abcd",
        "malformed-password-hash",
        "pbkdf2_sha256$invalid$abcd$abcd",
        "pbkdf2_sha256$600000$invalid-hex$abcd",
    ],
)
def test_invalid_password_hash(encoded):
    assert not verify_password(
        "TestPassword123!", encoded
    )