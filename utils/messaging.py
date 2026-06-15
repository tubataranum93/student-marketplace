"""
In-app messaging and notifications.

Implements:
  - User Story 4 / Functional Req 4: Contact seller via in-app chat
    (no personal phone numbers shared).
  - Functional Req 6: Notifications for new messages.

A "conversation" is uniquely identified by (listing_id, buyer_email,
seller_email). Messages are stored as individual rows.
"""

import uuid
from datetime import datetime

import pandas as pd

from utils.storage import read_messages, write_messages


def send_message(
    listing_id: str,
    listing_title: str,
    sender_email: str,
    receiver_email: str,
    message: str,
) -> tuple[bool, str]:
    if not message.strip():
        return False, "Cannot send an empty message."
    df = read_messages()
    new_row = {
        "id": str(uuid.uuid4()),
        "listing_id": listing_id,
        "listing_title": listing_title,
        "sender_email": sender_email,
        "receiver_email": receiver_email,
        "message": message.strip(),
        "is_read": "False",
        "timestamp": datetime.utcnow().isoformat(timespec="seconds"),
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    write_messages(df)
    return True, "Message sent."


def get_conversation(listing_id: str, user_a: str, user_b: str) -> pd.DataFrame:
    """All messages between two users about a specific listing, time-ordered."""
    df = read_messages()
    if df.empty:
        return df
    a, b = user_a.lower(), user_b.lower()
    mask = (df["listing_id"] == listing_id) & (
        (
            (df["sender_email"].str.lower() == a)
            & (df["receiver_email"].str.lower() == b)
        )
        | (
            (df["sender_email"].str.lower() == b)
            & (df["receiver_email"].str.lower() == a)
        )
    )
    return df[mask].sort_values("timestamp")


def get_inbox(user_email: str) -> pd.DataFrame:
    """Return one row per conversation involving the user (latest message)."""
    df = read_messages()
    if df.empty:
        return df
    email = user_email.lower()
    mask = (df["sender_email"].str.lower() == email) | (
        df["receiver_email"].str.lower() == email
    )
    df = df[mask].copy()
    if df.empty:
        return df

    # Identify the "other party" for each message.
    df["other"] = df.apply(
        lambda r: r["receiver_email"]
        if r["sender_email"].lower() == email
        else r["sender_email"],
        axis=1,
    )
    df["conv_key"] = df["listing_id"] + "|" + df["other"].str.lower()

    # Keep the most recent message per conversation.
    df = df.sort_values("timestamp")
    latest = df.groupby("conv_key", as_index=False).last()
    return latest.sort_values("timestamp", ascending=False)


def mark_read(listing_id: str, sender_email: str, receiver_email: str) -> None:
    """Mark messages from sender->receiver in this listing as read."""
    df = read_messages()
    if df.empty:
        return
    mask = (
        (df["listing_id"] == listing_id)
        & (df["sender_email"].str.lower() == sender_email.lower())
        & (df["receiver_email"].str.lower() == receiver_email.lower())
    )
    df.loc[mask, "is_read"] = "True"
    write_messages(df)


def unread_count(user_email: str) -> int:
    """Number of unread messages addressed to the user (for notifications)."""
    df = read_messages()
    if df.empty:
        return 0
    mask = (df["receiver_email"].str.lower() == user_email.lower()) & (
        df["is_read"] == "False"
    )
    return int(mask.sum())

