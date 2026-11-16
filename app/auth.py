
import sqlite3
import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, status

from app.database import get_connection
from app.schemas import RegisterRequest, LoginRequest
from app.security import hash_password, verify_password


router = APIRouter()


# --------------------------------------------------
# 1. USER REGISTRATION
# --------------------------------------------------

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: RegisterRequest):

    # Hash the password before storing it.
    password_hash = hash_password(user.password)

    try:
        with get_connection() as connection:

            connection.execute(
                """
                INSERT INTO users (username, password_hash)
                VALUES (?, ?)
                """,
                (user.username, password_hash)
            )

            connection.commit()

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists."
        )

    return {
        "message": "User registered successfully.",
        "username": user.username,
        "role": "user"
    }


# --------------------------------------------------
# 2. USER LOGIN
# --------------------------------------------------

@router.post("/login")
def login_user(user: LoginRequest):

    now = datetime.now(timezone.utc)

    now_text = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    with get_connection() as connection:

        # Find the registered account.
        account = connection.execute(
            """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE username = ?
            """,
            (user.username,)
        ).fetchone()

        # Reject unknown usernames.
        if account is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password."
            )

        user_id = account["user_id"]

        # Retrieve failed login information.
        attempts = connection.execute(
            """
            SELECT failed_attempts, locked_until
            FROM login_attempts
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        # Check whether the account is locked.
        if attempts and attempts["locked_until"]:

            locked_until = datetime.strptime(
                attempts["locked_until"],
                "%Y-%m-%dT%H:%M:%SZ"
            ).replace(tzinfo=timezone.utc)

            if now < locked_until:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Account temporarily locked. Try again later."
                )

            # Lockout period has expired.
            connection.execute(
                """
                UPDATE login_attempts
                SET failed_attempts = 0,
                    locked_until = NULL
                WHERE user_id = ?
                """,
                (user_id,)
            )

            connection.commit()

            attempts = None

        # Verify the submitted password.
        password_valid = verify_password(
            user.password,
            account["password_hash"]
        )

        # Handle incorrect password.
        if not password_valid:

            failed_count = (
                attempts["failed_attempts"] if attempts else 0
            ) + 1

            locked_until_text = None

            # Lock account after five failures.
            if failed_count >= 5:

                locked_until_text = (
                    now + timedelta(minutes=15)
                ).strftime("%Y-%m-%dT%H:%M:%SZ")

            connection.execute(
                """
                INSERT INTO login_attempts
                    (user_id, failed_attempts, locked_until, last_failed_at)
                VALUES (?, ?, ?, ?)

                ON CONFLICT(user_id) DO UPDATE SET
                    failed_attempts = excluded.failed_attempts,
                    locked_until = excluded.locked_until,
                    last_failed_at = excluded.last_failed_at
                """,
                (
                    user_id,
                    failed_count,
                    locked_until_text,
                    now_text
                )
            )

            connection.commit()

            if failed_count >= 5:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Account temporarily locked for 15 minutes."
                )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password."
            )

        # Successful login: reset failed attempts.
        connection.execute(
            """
            INSERT INTO login_attempts
                (user_id, failed_attempts, locked_until, last_failed_at)
            VALUES (?, 0, NULL, NULL)

            ON CONFLICT(user_id) DO UPDATE SET
                failed_attempts = 0,
                locked_until = NULL,
                last_failed_at = NULL
            """,
            (user_id,)
        )

        # Generate a cryptographically random session token.
        session_token = secrets.token_urlsafe(32)

        # Hash the token before storing it.
        token_hash = hashlib.sha256(
            session_token.encode("utf-8")
        ).hexdigest()

        # Session expires after one hour.
        expires_at = (
            now + timedelta(hours=1)
        ).strftime("%Y-%m-%dT%H:%M:%SZ")

        connection.execute(
            """
            INSERT INTO sessions
                (user_id, token_hash, expires_at)
            VALUES (?, ?, ?)
            """,
            (user_id, token_hash, expires_at)
        )

        connection.commit()

    # Return the original token to the client.
    return {
        "message": "Login successful.",
        "session_token": session_token,
        "token_type": "Bearer",
        "expires_in": 3600
    }
