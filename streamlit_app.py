import streamlit as st
from utils.auth import login, sign_up
from utils.config import (
    CATEGORIES,
    CONDITIONS,
    COURSES,
    PLACEHOLDER_IMAGE,
    STATUSES,
    YEARS,
)
from utils.listings import (
    create_listing,
    delete_listing,
    get_listing,
    get_user_listings,
    search_listings,
    set_status,
)
from utils.messaging import (
    get_conversation,
    get_inbox,
    mark_read,
    send_message,
    unread_count,
)

st.set_page_config(
    page_title="Student Marketplace",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Session state helpers
# ---------------------------------------------------------------------------
def init_state() -> None:
    st.session_state.setdefault("user", None)
    st.session_state.setdefault("page", "Browse")
    st.session_state.setdefault("active_listing", None)
    st.session_state.setdefault("active_conv", None)  # (listing_id, other_email)


def go(page: str) -> None:
    st.session_state.page = page


def logout() -> None:
    st.session_state.user = None
    st.session_state.page = "Browse"
    st.session_state.active_listing = None
    st.session_state.active_conv = None


# ---------------------------------------------------------------------------
# Auth screen
# ---------------------------------------------------------------------------
def render_auth() -> None:
    st.title("🎓 Student Marketplace")
    st.caption(
        "Buy, sell, and exchange academic resources with verified students on your campus."
    )

    login_tab, signup_tab = st.tabs(["Log in", "Sign up"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Student email", placeholder="you@university.edu")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            ok, msg, user = login(email, password)
            if ok:
                st.session_state.user = user
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)
        st.info("Demo account — email: `alex@university.edu`, password: `password123`")

    with signup_tab:
        with st.form("signup_form"):
            name = st.text_input("Full name")
            email = st.text_input("Student email", placeholder="you@university.edu")
            col1, col2 = st.columns(2)
            with col1:
                course = st.selectbox("Course", COURSES)
            with col2:
                year = st.selectbox("Year", YEARS)
            password = st.text_input("Password (min 6 characters)", type="password")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            ok, msg = sign_up(name, email, course, year, password)
            if ok:
                st.success(msg)
            else:
                st.error(msg)


# ---------------------------------------------------------------------------
# Listing card / detail
# ---------------------------------------------------------------------------
STATUS_BADGE = {
    "available": "🟢 Available",
    "reserved": "🟡 Reserved",
    "sold": "🔴 Sold",
}


def render_listing_card(row: dict) -> None:
    with st.container(border=True):
        st.image(row.get("image_url") or PLACEHOLDER_IMAGE, use_container_width=True)
        st.markdown(f"**{row['title']}**")
        st.markdown(f"### ${row['price']}")
        st.caption(f"{row['category']} · {row['condition']}")
        st.caption(f"{STATUS_BADGE.get(row['status'], row['status'])}")
        if st.button("View details", key=f"view_{row['id']}", use_container_width=True):
            st.session_state.active_listing = row["id"]
            go("Listing")
            st.rerun()


def render_listing_detail() -> None:
    listing = get_listing(st.session_state.active_listing)
    if not listing:
        st.warning("This listing is no longer available.")
        if st.button("Back to browse"):
            go("Browse")
            st.rerun()
        return

    if st.button("← Back to browse"):
        go("Browse")
        st.rerun()

    col1, col2 = st.columns([1, 1])
    with col1:
        st.image(listing.get("image_url") or PLACEHOLDER_IMAGE, use_container_width=True)
    with col2:
        st.title(listing["title"])
        st.markdown(f"## ${listing['price']}")
        st.write(f"{STATUS_BADGE.get(listing['status'], listing['status'])}")
        st.write(f"**Category:** {listing['category']}")
        st.write(f"**Condition:** {listing['condition']}")
        st.write(f"**Course / Year:** {listing['course']} · {listing['year']}")
        st.write(f"**Seller:** {listing['seller_email']}")
        st.divider()
        st.write(listing["description"] or "_No description provided._")

    user = st.session_state.user
    st.divider()

    # Contact seller via in-app chat (no personal numbers shared).
    if listing["seller_email"].lower() == user["email"].lower():
        st.info("This is your own listing. Manage it from the 'My Listings' page.")
    else:
        st.subheader("Contact the seller")
        conv = get_conversation(listing["id"], user["email"], listing["seller_email"])
        for _, m in conv.iterrows():
            who = "You" if m["sender_email"].lower() == user["email"].lower() else "Seller"
            with st.chat_message("user" if who == "You" else "assistant"):
                st.markdown(f"**{who}** · {m['timestamp']}")
                st.write(m["message"])
        msg = st.chat_input("Message the seller about this item…")
        if msg:
            send_message(
                listing["id"],
                listing["title"],
                user["email"],
                listing["seller_email"],
                msg,
            )
            st.rerun()


# ---------------------------------------------------------------------------
# Browse / search page
# ---------------------------------------------------------------------------
def render_browse() -> None:
    st.title("Browse listings")

    with st.sidebar:
        st.subheader("Search & filters")
        keyword = st.text_input("Keyword", placeholder="e.g. calculus, calculator")
        category = st.selectbox("Category", ["All"] + CATEGORIES)
        condition = st.selectbox("Condition", ["All"] + CONDITIONS)
        st.markdown("**Browse by course / year**")
        course = st.selectbox("Course", ["All"] + COURSES)
        year = st.selectbox("Year", ["All"] + YEARS)
        price_range = st.slider("Price range ($)", 0, 200, (0, 200))
        include_sold = st.checkbox("Include sold items", value=False)

    results = search_listings(
        keyword=keyword,
        category=category,
        condition=condition,
        course=course,
        year=year,
        min_price=float(price_range[0]),
        max_price=float(price_range[1]),
        include_sold=include_sold,
    )

    st.caption(f"{len(results)} item(s) found")
    if results.empty:
        st.info("No listings match your filters. Try widening your search.")
        return

    rows = results.to_dict("records")
    cols_per_row = 3
    for i in range(0, len(rows), cols_per_row):
        cols = st.columns(cols_per_row)
        for col, row in zip(cols, rows[i : i + cols_per_row]):
            with col:
                render_listing_card(row)


# ---------------------------------------------------------------------------
# My listings page (create / edit / delete / status)
# ---------------------------------------------------------------------------
def render_my_listings() -> None:
    user = st.session_state.user
    st.title("My listings")

    with st.expander("➕ Post a new listing", expanded=False):
        with st.form("create_listing"):
            title = st.text_input("Title")
            col1, col2, col3 = st.columns(3)
            with col1:
                category = st.selectbox("Category", CATEGORIES)
            with col2:
                condition = st.selectbox("Condition", CONDITIONS)
            with col3:
                price = st.number_input("Price ($)", min_value=0.0, step=0.5)
            col4, col5 = st.columns(2)
            with col4:
                course = st.selectbox("Relevant course", COURSES)
            with col5:
                year = st.selectbox("Relevant year", YEARS)
            image_url = st.text_input(
                "Image URL", placeholder="https://… (paste a link to a photo)"
            )
            description = st.text_area("Description")
            submitted = st.form_submit_button("Post listing", use_container_width=True)
        if submitted:
            ok, msg = create_listing(
                user["email"],
                title,
                category,
                condition,
                price,
                description,
                image_url,
                course,
                year,
            )
            (st.success if ok else st.error)(msg)
            if ok:
                st.rerun()

    st.divider()
    mine = get_user_listings(user["email"])
    if mine.empty:
        st.info("You haven't posted any listings yet.")
        return

    for row in mine.to_dict("records"):
        with st.container(border=True):
            c1, c2, c3 = st.columns([1, 2, 2])
            with c1:
                st.image(row.get("image_url") or PLACEHOLDER_IMAGE, use_container_width=True)
            with c2:
                st.markdown(f"**{row['title']}**")
                st.write(f"${row['price']} · {row['category']} · {row['condition']}")
                st.caption(f"{STATUS_BADGE.get(row['status'], row['status'])}")
            with c3:
                new_status = st.selectbox(
                    "Status",
                    STATUSES,
                    index=STATUSES.index(row["status"]) if row["status"] in STATUSES else 0,
                    key=f"status_{row['id']}",
                )
                if new_status != row["status"]:
                    set_status(row["id"], new_status)
                    st.rerun()
                if st.button("🗑 Delete", key=f"del_{row['id']}", use_container_width=True):
                    delete_listing(row["id"])
                    st.rerun()


# ---------------------------------------------------------------------------
# Messages / inbox page
# ---------------------------------------------------------------------------
def render_messages() -> None:
    user = st.session_state.user
    st.title("Messages")

    inbox = get_inbox(user["email"])
    if inbox.empty:
        st.info("No conversations yet. Message a seller from a listing to get started.")
        return

    col_list, col_chat = st.columns([1, 2])

    with col_list:
        st.subheader("Conversations")
        for row in inbox.to_dict("records"):
            other = row["other"]
            unread = (
                row["receiver_email"].lower() == user["email"].lower()
                and row["is_read"] == "False"
            )
            label = f"{'🔵 ' if unread else ''}{other}\n{row['listing_title']}"
            if st.button(label, key=f"conv_{row['conv_key']}", use_container_width=True):
                st.session_state.active_conv = (row["listing_id"], other)
                mark_read(row["listing_id"], other, user["email"])
                st.rerun()

    with col_chat:
        if not st.session_state.active_conv:
            st.info("Select a conversation to view messages.")
            return
        listing_id, other = st.session_state.active_conv
        listing = get_listing(listing_id)
        title = listing["title"] if listing else "(listing removed)"
        st.subheader(f"Chat with {other}")
        st.caption(f"About: {title}")

        conv = get_conversation(listing_id, user["email"], other)
        for _, m in conv.iterrows():
            who = "You" if m["sender_email"].lower() == user["email"].lower() else other
            with st.chat_message("user" if who == "You" else "assistant"):
                st.markdown(f"**{who}** · {m['timestamp']}")
                st.write(m["message"])

        msg = st.chat_input("Type a message…")
        if msg:
            send_message(listing_id, title, user["email"], other, msg)
            st.rerun()


# ---------------------------------------------------------------------------
# Navigation shell
# ---------------------------------------------------------------------------
def render_nav() -> None:
    user = st.session_state.user
    with st.sidebar:
        st.markdown(f"### 🎓 Student Marketplace")
        st.write(f"Signed in as **{user['name']}**")
        st.caption(f"{user['course']} · {user['year']}")
        st.divider()

        unread = unread_count(user["email"])
        msg_label = f"Messages ({unread})" if unread else "Messages"

        if st.button("Browse", use_container_width=True):
            go("Browse")
            st.rerun()
        if st.button("My Listings", use_container_width=True):
            go("My Listings")
            st.rerun()
        if st.button(msg_label, use_container_width=True):
            go("Messages")
            st.rerun()
        st.divider()
        if st.button("Log out", use_container_width=True):
            logout()
            st.rerun()

    # Notification banner (Functional Req 6).
    if unread:
        st.toast(f"You have {unread} unread message(s).", icon="✉️")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    init_state()

    if st.session_state.user is None:
        render_auth()
        return

    render_nav()
    page = st.session_state.page
    if page == "Browse":
        render_browse()
    elif page == "Listing":
        render_listing_detail()
    elif page == "My Listings":
        render_my_listings()
    elif page == "Messages":
        render_messages()
    else:
        render_browse()


if __name__ == "__main__":
    main()
