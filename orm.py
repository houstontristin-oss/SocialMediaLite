"""SQLAlchemy database connection and session management."""

from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

from database import DB_PATH


def build_engine(path=DB_PATH):
    engine = create_engine(
        URL.create(
            "sqlite",
            database=str(Path(path).resolve()),
        )
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    return engine


@contextmanager
def database_session(path=DB_PATH):
    engine = build_engine(path)

    try:
        with Session(engine) as session, session.begin():
            yield session
    finally:
        engine.dispose()