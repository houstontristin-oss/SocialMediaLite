import pytest

import services
from database import initialize
from models import AuthSession, Base, Follow, Post, User
from orm import database_session


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "orm_test.db"
    initialize(path)
    return path


def test_model_metadata():
    assert set(Base.metadata.tables) == {
        "users",
        "posts",
        "followers",
        "sessions",
    }


def test_existing_user_access(database_path):
    user_id = services.register(
        "ormuser",
        "ormuser@example.test",
        "TestPassword123!",
        database_path,
    )

    with database_session(database_path) as session:
        user = session.get(User, user_id)

        assert user is not None
        assert user.username == "ormuser"


def test_existing_post_access(database_path):
    user_id = services.register(
        "ormuser",
        "ormuser@example.test",
        "TestPassword123!",
        database_path,
    )

    post_id = services.publish(
        user_id,
        "Testing SQLAlchemy integration.",
        database_path,
    )

    with database_session(database_path) as session:
        post = session.get(Post, post_id)

        assert post is not None
        assert post.body == "Testing SQLAlchemy integration."

    result = services.get_post(post_id, database_path)
    assert result["user_id"] == user_id


def test_missing_post(database_path):
    assert services.get_post(999, database_path) is None


def test_relationship_model_keys():
    assert set(Follow.__table__.primary_key.columns.keys()) == {
        "follower_id",
        "followed_id",
    }


def test_session_model_key():
    assert AuthSession.__table__.primary_key.columns.keys() == [
        "token_hash"
    ]