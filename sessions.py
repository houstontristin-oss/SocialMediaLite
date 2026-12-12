
"""Authentication session lifecycle management."""

import hashlib
import secrets
import time

from database import DB_PATH, connect

TOKEN_LIFETIME = 3600


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(user_id: int, path=DB_PATH) -> str:
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    expires_at = int(time.time()) + TOKEN_LIFETIME

    with connect(path) as conn:
        conn.execute(
            "DELETE FROM sessions WHERE expires_at <= ?",
            (int(time.time()),),
        )

        conn.execute(
            """
            INSERT INTO sessions (token_hash, user_id, expires_at)
            VALUES (?, ?, ?)
            """,
            (token_hash, user_id, expires_at),
        )

    return token


def validate_session(token: str, path=DB_PATH) -> int | None:
    with connect(path) as conn:
        row = conn.execute(
            """
            SELECT user_id FROM sessions
            WHERE token_hash = ? AND expires_at > ?
            """,
            (hash_token(token), int(time.time())),
        ).fetchone()

    return row["user_id"] if row else None


def revoke_session(token: str, path=DB_PATH) -> None:
    with connect(path) as conn:
        conn.execute(
            "DELETE FROM sessions WHERE token_hash = ?",
            (hash_token(token),),
        )
