
import services
import sessions
from database import connect, initialize


def test_token_storage_and_expiration(tmp_path):
    path = tmp_path / "sessions.db"
    initialize(path)

    user_id = services.register(
        "sessionuser",
        "session@example.test",
        "ExamplePassword123!",
        path=path,
    )

    token = sessions.create_session(user_id, path=path)

    with connect(path) as conn:
        row = conn.execute(
            "SELECT token_hash FROM sessions"
        ).fetchone()

        assert row["token_hash"] != token
        assert row["token_hash"] == sessions.hash_token(token)

    assert sessions.validate_session(token, path=path) == user_id

    with connect(path) as conn:
        conn.execute("UPDATE sessions SET expires_at = 0")

    assert sessions.validate_session(token, path=path) is None
