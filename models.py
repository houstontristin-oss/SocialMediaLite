"""SQLAlchemy models for the existing relational database."""

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    Text,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(
        Text(collation="NOCASE"), unique=True
    )
    email: Mapped[str] = mapped_column(
        Text(collation="NOCASE"), unique=True
    )
    password_hash: Mapped[str] = mapped_column(Text)
    bio: Mapped[str] = mapped_column(
        Text, server_default=text("''")
    )
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("CURRENT_TIMESTAMP")
    )


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = (
        CheckConstraint("length(trim(body)) BETWEEN 1 AND 280"),
        Index("posts_user_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("CURRENT_TIMESTAMP")
    )


class Follow(Base):
    __tablename__ = "followers"
    __table_args__ = (
        CheckConstraint("follower_id != followed_id"),
        Index("followers_followed_id", "followed_id"),
    )

    follower_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    followed_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )


class AuthSession(Base):
    __tablename__ = "sessions"
    __table_args__ = (
        Index("sessions_user_id", "user_id"),
    )

    token_hash: Mapped[str] = mapped_column(
        Text, primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE")
    )
    expires_at: Mapped[int] = mapped_column(Integer)