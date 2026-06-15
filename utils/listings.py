"""
Listings domain logic.

Implements:
  - User Story 2 / Functional Req 2: Listings CRUD (create, edit, delete)
  - User Story 3 / Functional Req 3: Search & filter (keyword, category, price, condition)
  - User Story 5 / Functional Req 5: Listing status (available / reserved / sold)
  - User Story 6: Browse by course / year
"""

import uuid
from datetime import datetime

import pandas as pd

from utils.config import PLACEHOLDER_IMAGE
from utils.storage import read_listings, write_listings


def create_listing(
    seller_email: str,
    title: str,
    category: str,
    condition: str,
    price: float,
    description: str,
    image_url: str,
    course: str,
    year: str,
) -> tuple[bool, str]:
    if not title.strip():
        return False, "Please enter a title for your listing."
    try:
        price = float(price)
        if price < 0:
            raise ValueError
    except (TypeError, ValueError):
        return False, "Please enter a valid price."

    df = read_listings()
    new_row = {
        "id": str(uuid.uuid4()),
        "seller_email": seller_email,
        "title": title.strip(),
        "category": category,
        "condition": condition,
        "price": f"{price:.2f}",
        "description": description.strip(),
        "image_url": image_url.strip() or PLACEHOLDER_IMAGE,
        "status": "available",
        "course": course,
        "year": year,
        "created_at": datetime.utcnow().isoformat(timespec="seconds"),
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    write_listings(df)
    return True, "Listing posted successfully."


def update_listing(listing_id: str, updates: dict) -> tuple[bool, str]:
    df = read_listings()
    idx = df.index[df["id"] == listing_id]
    if len(idx) == 0:
        return False, "Listing not found."
    for key, value in updates.items():
        if key in df.columns:
            df.loc[idx, key] = value
    write_listings(df)
    return True, "Listing updated."


def set_status(listing_id: str, status: str) -> tuple[bool, str]:
    return update_listing(listing_id, {"status": status})


def delete_listing(listing_id: str) -> tuple[bool, str]:
    df = read_listings()
    before = len(df)
    df = df[df["id"] != listing_id]
    if len(df) == before:
        return False, "Listing not found."
    write_listings(df)
    return True, "Listing deleted."


def get_listing(listing_id: str) -> dict | None:
    df = read_listings()
    match = df[df["id"] == listing_id]
    if match.empty:
        return None
    return match.iloc[0].to_dict()


def get_user_listings(seller_email: str) -> pd.DataFrame:
    df = read_listings()
    return df[df["seller_email"].str.lower() == seller_email.lower()].sort_values(
        "created_at", ascending=False
    )


def search_listings(
    keyword: str = "",
    category: str = "All",
    condition: str = "All",
    course: str = "All",
    year: str = "All",
    min_price: float | None = None,
    max_price: float | None = None,
    include_sold: bool = False,
) -> pd.DataFrame:
    """Return listings matching the given filters (PRD search sidebar)."""
    df = read_listings().copy()
    if df.empty:
        return df

    # Numeric price column for filtering/sorting.
    df["price_num"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0)

    if not include_sold:
        df = df[df["status"] != "sold"]

    if keyword.strip():
        kw = keyword.strip().lower()
        mask = (
            df["title"].str.lower().str.contains(kw, na=False)
            | df["description"].str.lower().str.contains(kw, na=False)
            | df["category"].str.lower().str.contains(kw, na=False)
        )
        df = df[mask]

    if category != "All":
        df = df[df["category"] == category]
    if condition != "All":
        df = df[df["condition"] == condition]
    if course != "All":
        df = df[df["course"] == course]
    if year != "All":
        df = df[df["year"] == year]
    if min_price is not None:
        df = df[df["price_num"] >= min_price]
    if max_price is not None:
        df = df[df["price_num"] <= max_price]

    return df.sort_values("created_at", ascending=False)
