"""Database connection helper for SQLite."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "business.db")


def get_connection() -> sqlite3.Connection:
    """Get a database connection with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize database with schema from SQL file."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    schema_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "database", "schema.sql"
    )
    with open(schema_path) as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


def query(sql: str, params: tuple = ()) -> list[dict]:
    """Execute a parameterized SELECT query and return list of dicts."""
    conn = get_connection()
    cursor = conn.execute(sql, params)
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def execute(sql: str, params: tuple = ()) -> int:
    """Execute a parameterized INSERT/UPDATE/DELETE. Returns rowcount."""
    conn = get_connection()
    cursor = conn.execute(sql, params)
    conn.commit()
    rc = cursor.rowcount
    conn.close()
    return rc
