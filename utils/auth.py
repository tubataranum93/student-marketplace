"""
Authentication and student verification.

Implements PRD User Story 1 (Student Sign Up & Verification): sign up / login
with a student email, where eligibility is verified by checking the email's
domain against an allow-list of university domains.

Passwords are hashed with PBKDF2-HMAC-SHA256 (never stored in plain text).
"""

import hashlib
import os
import re
import uuid
from datetime import datetime

from utils.config import ALLOWED_EMAIL_DOMAINS
from utils.storage import append_row, read_users

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------
def _hash_password(password: str, salt: bytes | None = None) -> str:
    """Return a salted PBKDF2 hash encoded as 'salt_hex$hash_hex'."""
    if salt is None:
        salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return f"{salt.hex()}${digest.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, _ = stored.split("$")
    except ValueError:
        return False
    return _hash_password(password, bytes.fromhex(salt_hex)) == stored


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def is_valid_email(email: str) -> bool:
    return bool(_EMAIL_RE.match(email.strip()))


def is_student_email(email: str) -> bool:
    """Domain check: email must end with an allowed university domain."""
    email = email.strip().lower()
    return any(email.endswith("@" + d) or email.endswith("." + d) for d in ALLOWED_EMAIL_DOMAINS)


def email_exists(email: str) -> bool:
    users = read_users()
    return email.strip().lower() in users["email"].str.lower().values


# ---------------------------------------------------------------------------
# Sign up / login
# ---------------------------------------------------------------------------
def sign_up(name: str, email: str, course: str, year: str, password: str) -> tuple[bool, str]:
    """Register a new verified student. Returns (success, message)."""
    name, email = name.strip(), email.strip().lower()

    if not name:
        return False, "Please enter your name."
    if not is_valid_email(email):
        return False, "Please enter a valid email address."
    if not is_student_email(email):
        allowed = ", ".join(ALLOWED_EMAIL_DOMAINS)
        return False, f"Only verified student emails are allowed. Accepted domains: {allowed}"
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if email_exists(email):
        return False, "An account with this email already exists. Please log in."

    append_row(
        "users",
        {
            "id": str(uuid.uuid4()),
            "name": name,
            "email": email,
            "course": course,
            "year": year,
            "password_hash": _hash_password(password),
            "created_at": datetime.utcnow().isoformat(timespec="seconds"),
        },
    )
    return True, "Account created successfully. You can now log in."


def login(email: str, password: str) -> tuple[bool, str, dict | None]:
    """Authenticate a user. Returns (success, message, user_dict)."""
    email = email.strip().lower()
    users = read_users()
    match = users[users["email"].str.lower() == email]

    if match.empty:
        return False, "No account found with this email. Please sign up.", None

    row = match.iloc[0]
    if not _verify_password(password, row["password_hash"]):
        return False, "Incorrect password. Please try again.", None

    user = {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "course": row["course"],
        "year": row["year"],
    }
    return True, f"Welcome back, {user['name']}!", user


def get_user_by_email(email: str) -> dict | None:
    users = read_users()
    match = users[users["email"].str.lower() == email.strip().lower()]
    if match.empty:
        return None
    row = match.iloc[0]
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "course": row["course"],
        "year": row["year"],
    }
