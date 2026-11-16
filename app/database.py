
import sqlite3
from pathlib import Path

# Database file will be created in the project root
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "nestack.db"


def get_connection():
    """Create a SQLite database connection."""

    connection = sqlite3.connect(DB_PATH)

    # Return database rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    # Enable foreign key enforcement
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    """Create all required database tables."""

    with get_connection() as connection:

        # 1. USERS TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
                    CHECK (role IN ('user', 'admin')),
                created_at TEXT NOT NULL DEFAULT
                    (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
            )
        """)

        # 2. SESSIONS TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT
                    (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                expires_at TEXT NOT NULL,
                revoked_at TEXT,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            )
        """)

        # 3. RECORDS TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT
                    (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                FOREIGN KEY (owner_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            )
        """)

        # 4. LOGIN ATTEMPTS TABLE
        connection.execute("""
            CREATE TABLE IF NOT EXISTS login_attempts (
                user_id INTEGER PRIMARY KEY,
                failed_attempts INTEGER NOT NULL DEFAULT 0
                    CHECK (failed_attempts >= 0),
                locked_until TEXT,
                last_failed_at TEXT,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
            )
        """)

        # Indexes for frequently used lookups
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_records_owner
            ON records(owner_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_user
            ON sessions(user_id)
        """)

        connection.commit()

    print("Database initialized successfully!")
    print(f"Database location: {DB_PATH}")
