"""Business logic independent of CLI input and output."""
import re

from database import DB_PATH, connect, hash_password, verify_password
from models import Post
from orm import database_session


def register(username, email, password, path=DB_PATH):
    username, email = username.strip(), email.strip()
    if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
        raise ValueError("Username must contain 3–30 letters, digits or underscores.")
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("Enter a valid email address.")
    if not 12 <= len(password) <= 128:
        raise ValueError("Password must contain 12–128 characters.")
    with connect(path) as conn:
        return conn.execute(
            "INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",
            (username, email, hash_password(password)),
        ).lastrowid

def authenticate(username, password, path=DB_PATH):
    with connect(path) as conn:
        row = conn.execute("SELECT id,password_hash FROM users WHERE username=?", (username.strip(),)).fetchone()
    return row["id"] if row and verify_password(password, row["password_hash"]) else None

def profile(user_id, path=DB_PATH):
    with connect(path) as conn:
        return conn.execute("SELECT id,username,email,bio,created_at FROM users WHERE id=?", (user_id,)).fetchone()


def public_profile(username, path=DB_PATH):
    with connect(path) as conn:
        return conn.execute(
            """
            SELECT id, username, bio, created_at
            FROM users
            WHERE username = ?
            """,
            (username.strip(),),
        ).fetchone()


def update_bio(user_id, bio, path=DB_PATH):
    if len(bio) > 160:
        raise ValueError("Bio must be 160 characters or fewer.")
    with connect(path) as conn:
        conn.execute("UPDATE users SET bio=? WHERE id=?", (bio, user_id))

def publish(user_id, body, path=DB_PATH):
    body = body.strip()
    if not 1 <= len(body) <= 280:
        raise ValueError("Post must contain 1–280 characters.")
    with connect(path) as conn:
        return conn.execute("INSERT INTO posts(user_id,body) VALUES(?,?)", (user_id, body)).lastrowid

def get_post(post_id, path=DB_PATH):
    with database_session(path) as session:
        post = session.get(Post, post_id)

        if post is None:
            return None

        return {
            "id": post.id,
            "user_id": post.user_id,
            "body": post.body,
            "created_at": post.created_at,
        }

def posts(user_id, path=DB_PATH):
    with connect(path) as conn:
        return conn.execute("SELECT id,body,created_at FROM posts WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()

def follow(user_id, username, path=DB_PATH):
    with connect(path) as conn:
        target = conn.execute("SELECT id FROM users WHERE username=?", (username.strip(),)).fetchone()
        if not target or target["id"] == user_id:
            raise ValueError("Choose another existing user.")
        conn.execute("INSERT INTO followers VALUES(?,?) ON CONFLICT DO NOTHING", (user_id, target["id"]))

def unfollow(user_id, username, path=DB_PATH):
    with connect(path) as conn:
        conn.execute("DELETE FROM followers WHERE follower_id=? AND followed_id IN (SELECT id FROM users WHERE username=?)", (user_id, username.strip()))

def connections(user_id, incoming, path=DB_PATH):
    query = (
        "SELECT u.username FROM users u JOIN followers f ON u.id=f.follower_id WHERE f.followed_id=?"
        if incoming else
        "SELECT u.username FROM users u JOIN followers f ON u.id=f.followed_id WHERE f.follower_id=?"
    )
    with connect(path) as conn:
        return conn.execute(query + " ORDER BY u.username", (user_id,)).fetchall()

def feed(user_id, path=DB_PATH):
    with connect(path) as conn:
        return conn.execute(
            """
            SELECT p.id, p.user_id, u.username, p.body, p.created_at
            FROM posts p
            JOIN users u ON u.id = p.user_id
            WHERE p.user_id = ?
               OR p.user_id IN (
                   SELECT followed_id
                   FROM followers
                   WHERE follower_id = ?
               )
            ORDER BY p.id DESC
            LIMIT 100
            """,
            (user_id, user_id),
        ).fetchall()
