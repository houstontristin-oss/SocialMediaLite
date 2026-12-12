import sqlite3
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

import services
from database import initialize
from orm import build_engine

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_TABLES = {
    "users",
    "posts",
    "followers",
    "sessions",
    "alembic_version",
}


def migration_config(tmp_path, monkeypatch):
    path = tmp_path / "migration_test.db"

    monkeypatch.setenv(
        "SOCIAL_MEDIA_MIGRATION_DB", str(path)
    )

    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option(
        "script_location", str(ROOT / "migrations")
    )

    return config, path


def get_tables(path):
    engine = build_engine(path)

    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_migration_upgrade(tmp_path, monkeypatch):
    config, path = migration_config(tmp_path, monkeypatch)

    command.upgrade(config, "head")

    assert get_tables(path) == EXPECTED_TABLES


def test_migration_downgrade(tmp_path, monkeypatch):
    config, path = migration_config(tmp_path, monkeypatch)

    command.upgrade(config, "head")
    command.downgrade(config, "base")

    assert get_tables(path) == {"alembic_version"}

    command.upgrade(config, "head")

    assert get_tables(path) == EXPECTED_TABLES


def test_migrated_database_compatibility(tmp_path, monkeypatch):
    config, path = migration_config(tmp_path, monkeypatch)

    command.upgrade(config, "head")

    user_id = services.register(
        "migrationuser",
        "migration@example.test",
        "TestPassword123!",
        path,
    )

    post_id = services.publish(
        user_id,
        "Database migration test.",
        path,
    )

    post = services.get_post(post_id, path)

    assert post["user_id"] == user_id
    assert post["body"] == "Database migration test."


def test_schema_consistency(tmp_path, monkeypatch):
    config, _ = migration_config(tmp_path, monkeypatch)

    command.upgrade(config, "head")
    command.check(config)


def test_legacy_database_baseline(tmp_path, monkeypatch):
    config, path = migration_config(tmp_path, monkeypatch)

    initialize(path)

    user_id = services.register(
        "legacyuser",
        "legacy@example.test",
        "TestPassword123!",
        path,
    )

    post_id = services.publish(
        user_id,
        "Existing data before Alembic.",
        path,
    )

    command.stamp(config, "head")

    post = services.get_post(post_id, path)

    assert post["user_id"] == user_id
    assert post["body"] == "Existing data before Alembic."
    assert get_tables(path) == EXPECTED_TABLES


def test_legacy_foreign_key_constraints(tmp_path):
    path = tmp_path / "legacy.db"
    initialize(path)

    expected = {
        "posts": {"user_id"},
        "followers": {"follower_id", "followed_id"},
        "sessions": {"user_id"},
    }

    connection = sqlite3.connect(path)

    try:
        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall() == []

        for table, columns in expected.items():
            keys = connection.execute(
                f"PRAGMA foreign_key_list({table})"
            ).fetchall()

            assert {key[3] for key in keys} == columns
            assert all(key[2] == "users" for key in keys)
            assert all(key[4] == "id" for key in keys)
            assert all(key[6] == "CASCADE" for key in keys)

    finally:
        connection.close()
