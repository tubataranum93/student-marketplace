"""
CSV-backed storage layer.

This module is the single source of truth for reading and writing the app's
data. Everything is stored in plain CSV files (users, listings, messages) so the
project stays free, simple, and easy to inspect.

NOTE ON PERSISTENCE: Streamlit Community Cloud uses an ephemeral filesystem, so
CSV writes persist while the app is running but reset when the app reboots or
redeploys. This is fine for a student-led MVP/demo. To make data permanent,
swap the read/write functions here for a hosted database (e.g. Supabase) without
touching the rest of the app.
"""

import os
import threading

import pandas as pd

from utils.config import (
    DATA_DIR,
    LISTINGS_CSV,
    MESSAGES_CSV,
    USERS_CSV,
)

# A lock keeps concurrent Streamlit sessions from corrupting a CSV mid-write.
_LOCK = threading.Lock()

# Column schemas for each CSV file.
USERS_COLUMNS = [
    "id",
    "name",
    "email",
    "course",
    "year",
    "password_hash",
    "created_at",
]

LISTINGS_COLUMNS = [
    "id",
    "seller_email",
    "title",
    "category",
    "condition",
    "price",
    "description",
    "image_url",
    "status",
    "course",
    "year",
    "created_at",
]

MESSAGES_COLUMNS = [
    "id",
    "listing_id",
    "listing_title",
    "sender_email",
    "receiver_email",
    "message",
    "is_read",
    "timestamp",
]

_SCHEMAS = {
    USERS_CSV: USERS_COLUMNS,
    LISTINGS_CSV: LISTINGS_COLUMNS,
    MESSAGES_CSV: MESSAGES_COLUMNS,
}


def _ensure_files() -> None:
    """Create the data directory and empty CSVs (with headers) if missing."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for path, columns in _SCHEMAS.items():
        if not os.path.exists(path):
            pd.DataFrame(columns=columns).to_csv(path, index=False)


def _read(path: str) -> pd.DataFrame:
    """Read a CSV into a DataFrame, guaranteeing the expected columns exist."""
    _ensure_files()
    columns = _SCHEMAS[path]
    try:
        df = pd.read_csv(path, dtype=str).fillna("")
    except (pd.errors.EmptyDataError, FileNotFoundError):
        df = pd.DataFrame(columns=columns)
    # Make sure every expected column is present even if the file is older.
    for col in columns:
        if col not in df.columns:
            df[col] = ""
    return df[columns]


def _write(path: str, df: pd.DataFrame) -> None:
    """Persist a DataFrame back to its CSV file (thread-safe)."""
    with _LOCK:
        df.to_csv(path, index=False)


# ---------------------------------------------------------------------------
# Public read helpers
# ---------------------------------------------------------------------------
def read_users() -> pd.DataFrame:
    return _read(USERS_CSV)


def read_listings() -> pd.DataFrame:
    return _read(LISTINGS_CSV)


def read_messages() -> pd.DataFrame:
    return _read(MESSAGES_CSV)


# ---------------------------------------------------------------------------
# Public write helpers
# ---------------------------------------------------------------------------
def write_users(df: pd.DataFrame) -> None:
    _write(USERS_CSV, df)


def write_listings(df: pd.DataFrame) -> None:
    _write(LISTINGS_CSV, df)


def write_messages(df: pd.DataFrame) -> None:
    _write(MESSAGES_CSV, df)


def append_row(path_key: str, row: dict) -> None:
    """Append a single record to one of the CSV files.

    path_key: "users" | "listings" | "messages"
    """
    path = {"users": USERS_CSV, "listings": LISTINGS_CSV, "messages": MESSAGES_CSV}[
        path_key
    ]
    df = _read(path)
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    _write(path, df)
