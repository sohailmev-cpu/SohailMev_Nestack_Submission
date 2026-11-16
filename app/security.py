import bcrypt


def hash_password(password: str) -> str:
    """Convert a plain-text password into a secure bcrypt hash."""

    if not isinstance(password, str):
        raise ValueError("Password must be text.")

    password_bytes = password.encode("utf-8")

    if len(password_bytes) < 8:
        raise ValueError("Password must contain at least 8 bytes.")

    if len(password_bytes) > 72:
        raise ValueError("Password must not exceed 72 bytes.")

    # Generate a random salt and create the password hash.
    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt(rounds=12)
    )

    return hashed.decode("utf-8")


def verify_password(password: str, stored_hash: str) -> bool:
    """Check whether a password matches its stored bcrypt hash."""

    if not isinstance(password, str):
        return False

    if not isinstance(stored_hash, str):
        return False

    password_bytes = password.encode("utf-8")

    if len(password_bytes) > 72:
        return False

    try:
        return bcrypt.checkpw(
            password_bytes,
            stored_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False