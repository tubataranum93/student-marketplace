 # 🎓 Student Marketplace

A student-only platform to **buy, sell, and exchange** academic resources —
textbooks, calculators, notes, stationery, lab coats, and more. Built with
**Python + Streamlit**, designed to run for free on **GitHub Codespaces** and
deploy to **Streamlit Community Cloud**.

This app implements the Product Requirements Document (PRD): verified student
sign-up, listings CRUD, search & filters, in-app chat, listing status, browse by
course/year, and message notifications.

---

## Features (mapped to the PRD)

| PRD requirement | Where it lives |
| --- | --- |
| Student sign-up & verification (email domain check) | `utils/auth.py` |
| Create / edit / delete listings | `utils/listings.py`, "My Listings" page |
| Search & filter (keyword, category, price, condition) | `utils/listings.py`, "Browse" sidebar |
| Browse by course / year | "Browse" sidebar filters |
| In-app messaging (no phone numbers shared) | `utils/messaging.py`, listing detail + "Messages" page |
| Mark item as available / reserved / sold | "My Listings" status selector |
| New-message notifications | sidebar badge + toast |

---

## Project structure

```
.
├── streamlit_app.py            # Main entry point (UI + navigation)
├── requirements.txt            # Python dependencies
├── README.md
├── .devcontainer/
│   └── devcontainer.json       # GitHub Codespaces setup (auto-runs the app)
├── .streamlit/
│   └── config.toml             # Theme + server config
├── data/                       # CSV "database" (seeded with demo data)
│   ├── users.csv               # id, name, email, course, year, password_hash, created_at
│   ├── listings.csv            # id, seller_email, title, category, condition, price, ...
│   └── messages.csv            # id, listing_id, sender_email, receiver_email, message, ...
└── utils/
    ├── config.py               # Allowed email domains, categories, etc.
    ├── storage.py              # CSV read/write layer
    ├── auth.py                 # Sign-up, login, password hashing, domain check
    ├── listings.py             # Listings CRUD + search/filter
    └── messaging.py            # In-app chat + notifications
```

---

## Run locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open http://localhost:8501.

**Demo account** — email: `alex@university.edu`, password: `password123`
(A second account `sam@university.edu` / `password123` also exists, so you can
test buyer ↔ seller chat by logging in as each.)

---

## Run in GitHub Codespaces

1. Push this repo to GitHub.
2. Click **Code → Codespaces → Create codespace on main**.
3. The devcontainer installs dependencies and launches Streamlit automatically.
4. When prompted, open the forwarded **port 8501** in the browser.

---

## Deploy to Streamlit Community Cloud

1. Push this repo to a **public GitHub repository**.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select your repo/branch, and set the main file path to
   `streamlit_app.py`.
4. Click **Deploy**. That's it — `requirements.txt` is detected automatically.

---

## Configure for your campus

Edit `utils/config.py`:

- `ALLOWED_EMAIL_DOMAINS` — the university domains permitted to sign up.
- `CATEGORIES`, `CONDITIONS`, `COURSES`, `YEARS` — catalog options.

---

## Image handling

Listings reference photos by **URL** (an `image_url` column in `listings.csv`).
When posting a listing, paste a link to a hosted image. This keeps the project
free and avoids file storage.

---

## ⚠️ Note on data persistence

Data is stored in plain **CSV files** under `data/`. Streamlit Community Cloud
uses an **ephemeral filesystem**, so any listings/messages created after deploy
will **reset when the app reboots or redeploys**. This is fine for an MVP/demo.

To make data permanent later, replace the read/write functions in
`utils/storage.py` with a hosted database (e.g. Supabase, Neon) — the rest of the
app does not need to change.
