"""Alembic migration environment for SocialMediaLite."""

import os
from logging.config import fileConfig

from alembic import context

from models import Base
from orm import build_engine

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_path():
    path = os.environ.get("SOCIAL_MEDIA_MIGRATION_DB")

    if not path:
        raise RuntimeError(
            "Set SOCIAL_MEDIA_MIGRATION_DB explicitly."
        )

    return path


def run_migrations_online():
    engine = build_engine(get_database_path())

    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                render_as_batch=True,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not configured.")

run_migrations_online()