"""Tiny SQLite layer for users. One connection per call keeps it simple and thread-safe."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from . import config
from .security_hash import hash_password

ROLES = ("supervisor",)   # one kind of login


@contextmanager
def connect():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with connect() as c:
        c.execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                role TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )"""
        )
        c.execute(
            """CREATE TABLE IF NOT EXISTS machines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                type TEXT NOT NULL,
                air_temp REAL NOT NULL,
                process_temp REAL NOT NULL,
                rpm REAL NOT NULL,
                torque REAL NOT NULL,
                tool_wear REAL NOT NULL,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_by TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )"""
        )
        c.execute(
            """CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER NOT NULL REFERENCES machines(id) ON DELETE CASCADE,
                type TEXT NOT NULL,
                air_temp REAL NOT NULL,
                process_temp REAL NOT NULL,
                rpm REAL NOT NULL,
                torque REAL NOT NULL,
                tool_wear REAL NOT NULL,
                probability REAL NOT NULL,
                status TEXT NOT NULL,
                changed_by TEXT NOT NULL,
                changed_at TEXT NOT NULL
            )"""
        )
        _migrate(c)


def _migrate(c):
    """Older versions had worker and admin roles. There is only one login type now."""
    c.execute("UPDATE users SET role = 'supervisor' WHERE role != 'supervisor'")


def user_count():
    with connect() as c:
        return c.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def create_user(name, email, password, role):
    with connect() as c:
        cur = c.execute(
            "INSERT INTO users (name, email, role, password_hash, created_at) VALUES (?,?,?,?,?)",
            (name.strip(), email.strip().lower(), role, hash_password(password), now()),
        )
        return cur.lastrowid


def get_user_by_email(email):
    with connect() as c:
        return c.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()


def get_user(user_id):
    with connect() as c:
        return c.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def list_users():
    with connect() as c:
        return c.execute("SELECT * FROM users ORDER BY id").fetchall()


def update_user(user_id, role=None, active=None, password=None):
    with connect() as c:
        if role is not None:
            c.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
        if active is not None:
            c.execute("UPDATE users SET active = ? WHERE id = ?", (1 if active else 0, user_id))
        if password is not None:
            c.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(password), user_id))


def public_user(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "active": bool(row["active"]),
        "created_at": row["created_at"],
    }
