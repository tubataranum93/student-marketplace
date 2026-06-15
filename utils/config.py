"""
Central configuration for the Student Marketplace app.

Keeping shared constants in one place makes it easy to adapt the app for a new
campus (just edit ALLOWED_EMAIL_DOMAINS) or extend the catalog (CATEGORIES).
"""

import os

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
# All persistent data lives in CSV files inside the /data directory.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

USERS_CSV = os.path.join(DATA_DIR, "users.csv")
LISTINGS_CSV = os.path.join(DATA_DIR, "listings.csv")
MESSAGES_CSV = os.path.join(DATA_DIR, "messages.csv")

# ---------------------------------------------------------------------------
# Student verification (PRD: User Story 1 - domain check against university list)
# ---------------------------------------------------------------------------
# Only emails ending with one of these domains can sign up. Add your campus
# domains here. Example: "university.edu", "students.cam.ac.uk".
ALLOWED_EMAIL_DOMAINS = [
    "university.edu",
    "students.university.edu",
    "uni.edu",
    "college.edu",
]

# ---------------------------------------------------------------------------
# Catalog options (PRD: textbooks, calculators, notes, stationery, other)
# ---------------------------------------------------------------------------
CATEGORIES = [
    "Textbooks",
    "Calculators",
    "Notes",
    "Stationery",
    "Lab Coats",
    "Lab Equipment",
    "Other",
]

CONDITIONS = ["New", "Like New", "Good", "Fair"]

# PRD: Mark Item as Sold -> available / reserved / sold
STATUSES = ["available", "reserved", "sold"]

# Used for "Browse by Course/Year" (PRD User Story 6)
YEARS = ["1st Year", "2nd Year", "3rd Year", "4th Year", "Postgraduate"]

COURSES = [
    "Computer Science",
    "Engineering",
    "Medicine",
    "Biology",
    "Chemistry",
    "Physics",
    "Mathematics",
    "Business",
    "Law",
    "Arts & Humanities",
    "Other",
]

# Fallback image when a listing has no image URL.
PLACEHOLDER_IMAGE = "https://placehold.co/600x400?text=No+Image"
