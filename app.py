"""Main Streamlit web application for FindIt AI."""

from datetime import date
import html
import streamlit as st

from config import (
    APP_ICON,
    APP_NAME,
    APP_SUBTITLE,
    CAMPUS_LOCATIONS,
    COMMON_COLORS,
    CONFIDENCE_THRESHOLDS,
    ITEM_CATEGORIES,
    MATCH_WEIGHTS,
    PRIVACY_NOTICE,
    RECENT_ITEMS_LIMIT,
    THEME_COLORS,
)
from database import (
    get_all_items,
    get_dashboard_counts,
    get_item_by_id,
    get_opposite_items,
    initialize_database,
    insert_item,
)
from matcher import count_possible_match_pairs, find_matches


def inject_custom_styles() -> None:
    """Apply clean navy, white, and subtle blue styling across the app."""
    c = THEME_COLORS
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {c["background"]};
            color: {c["text_primary"]};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {c["navy"]};
            color: #FFFFFF;
        }}
        section[data-testid="stSidebar"] * {{
            color: #F8FAFC;
        }}
        .hero-banner {{
            background: linear-gradient(135deg, {c["navy"]} 0%, {c["navy_light"]} 100%);
            color: #FFFFFF;
            padding: 1.5rem 1.75rem;
            border-radius: 12px;
            margin-bottom: 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 41, 66, 0.12);
        }}
        .hero-banner h1 {{
            margin: 0;
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
        }}
        .hero-banner p {{
            margin: 0.35rem 0 0 0;
            color: #DBEAFE;
            font-size: 0.98rem;
        }}
        .metric-card {{
            background-color: {c["card_bg"]};
            border: 1px solid {c["border"]};
            border-top: 4px solid {c["accent_blue"]};
            border-radius: 10px;
            padding: 1rem 1.1rem;
            min-height: 104px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        }}
        .metric-label {{
            font-size: 0.85rem;
            color: {c["text_muted"]};
            font-weight: 600;
            margin-bottom: 0.25rem;
        }}
        .metric-value {{
            font-size: 1.85rem;
            font-weight: 700;
            color: {c["navy"]};
            line-height: 1.2;
        }}
        .item-card {{
            background-color: {c["card_bg"]};
            border: 1px solid {c["border"]};
            border-radius: 10px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }}
        .badge {{
            display: inline-block;
            padding: 0.18rem 0.55rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
            margin-right: 0.35rem;
        }}
        .badge-lost {{
            background-color: #FEE2E2;
            color: #991B1B;
        }}
        .badge-found {{
            background-color: #DBEAFE;
            color: #1E40AF;
        }}
        .badge-high {{
            background-color: {c["high_bg"]};
            color: {c["high_text"]};
        }}
        .badge-medium {{
            background-color: {c["medium_bg"]};
            color: {c["medium_text"]};
        }}
        .badge-low {{
            background-color: {c["low_bg"]};
            color: {c["low_text"]};
        }}
        .privacy-box {{
            background-color: {c["accent_soft"]};
            border-left: 4px solid {c["accent_blue"]};
            padding: 0.75rem 1rem;
            border-radius: 6px;
            font-size: 0.88rem;
            color: {c["navy"]};
            margin: 0.75rem 0;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _escape(value: object) -> str:
    """Safely HTML-escape text rendered inside custom HTML cards."""
    return html.escape(str(value or ""))


def _confidence_badge_class(confidence: str) -> str:
    """Map confidence classification label to its CSS badge class."""
    if confidence == "High Match":
        return "badge-high"
    if confidence == "Medium Match":
        return "badge-medium"
    return "badge-low"


def render_item_badges(item: dict) -> str:
    """Return HTML badge for Lost or Found item type."""
    report_type = item.get("report_type", "lost")
    type_class = "badge-lost" if report_type == "lost" else "badge-found"
    type_label = "LOST" if report_type == "lost" else "FOUND"
    return f'<span class="badge {type_class}">{type_label}</span>'


def render_match_card(match: dict, show_contact: bool = True) -> None:
    """Render an explainable AI match card with score, reasons, and breakdown."""
    item = match["item"]
    score = match["score"]
    confidence = match["confidence"]
    badge_cls = _confidence_badge_class(confidence)
    item_badges = render_item_badges(item)
    brand_text = f" | Brand: {_escape(item['brand'])}" if item.get("brand") else ""

    reasons_html = "".join(f"<li>{_escape(reason)}</li>" for reason in match["reasons"])

    st.markdown(
        f"""
        <div class="item-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    {item_badges}
                    <strong style="font-size:1.08rem; color:{THEME_COLORS['navy']};">
                        {_escape(item['item_name'])}
                    </strong>
                </div>
                <div>
                    <span class="badge {badge_cls}">{confidence}: {score}%</span>
                </div>
            </div>
            <div style="margin-top:0.45rem; font-size:0.88rem; color:{THEME_COLORS['text_muted']};">
                Category: <strong>{_escape(item['category'])}</strong> |
                Color: <strong>{_escape(item['color'])}</strong>{brand_text} |
                Location: <strong>{_escape(item['location'])}</strong> |
                Date: <strong>{_escape(item['item_date'])}</strong>
            </div>
            <p style="margin:0.55rem 0 0.45rem 0; font-size:0.92rem;">
                {_escape(item['description'])}
            </p>
            <div style="font-size:0.88rem; color:{THEME_COLORS['navy']};">
                <strong>Why it matched (AI Explanation):</strong>
                <ul style="margin:0.25rem 0 0.35rem 1.2rem; padding:0;">
                    {reasons_html}
                </ul>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(f"Score Breakdown & Contact Info — {item['item_name']} ({score}%)"):
        bd = match["breakdown"]
        cols = st.columns(5)
        cols[0].metric("Category", f"{bd['category']}/{MATCH_WEIGHTS['category']}")
        cols[1].metric("Color", f"{bd['color']}/{MATCH_WEIGHTS['color']}")
        cols[2].metric("Location", f"{bd['location']}/{MATCH_WEIGHTS['location']}")
        cols[3].metric("Date", f"{bd['date']}/{MATCH_WEIGHTS['date']}")
        cols[4].metric("Description", f"{bd['description']}/{MATCH_WEIGHTS['description']}")

        if show_contact:
            st.markdown(
                f'<div class="privacy-box">{_escape(PRIVACY_NOTICE)}</div>',
                unsafe_allow_html=True,
            )
            role_label = "Student Name" if item["report_type"] == "lost" else "Finder's Name"
            st.write(f"**{role_label}:** {item['reporter_name']}")
            st.write(f"**Contact Information:** {item['contact_info']}")


def render_match_results_section(target_item: dict) -> None:
    """Run the AI matcher for a target item and display ranked explanations."""
    candidates = get_opposite_items(target_item["report_type"])
    matches = find_matches(target_item, candidates, min_score=0)

    opposite_label = "Found" if target_item["report_type"] == "lost" else "Lost"
    st.subheader(f"AI Matching Results ({len(matches)} {opposite_label} Items Compared)")
    st.caption(
        "Scores are heuristic match indicators (0–100%) ranked from highest to lowest, "
        "not statistical probabilities."
    )

    if not matches:
        st.info(f"No {opposite_label.lower()} items are currently in the database to compare.")
        return

    only_possible = st.checkbox(
        f"Show only Medium & High matches ({CONFIDENCE_THRESHOLDS['medium']}%+)",
        value=False,
        key=f"filter_possible_{target_item.get('id', 'new')}",
    )

    displayed = [
        m for m in matches if not only_possible or m["score"] >= CONFIDENCE_THRESHOLDS["medium"]
    ]

    if not displayed:
        st.info("No matches meet the Medium/High threshold yet. Uncheck the filter to view Low matches.")
        return

    for match in displayed:
        render_match_card(match, show_contact=True)


def render_dashboard_page() -> None:
    """Display summary metrics and recently reported items."""
    st.markdown(
        f"""
        <div class="hero-banner">
            <h1>{APP_ICON} {_escape(APP_NAME)}</h1>
            <p>{_escape(APP_SUBTITLE)} | Connecting students with lost belongings using explainable AI</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    counts = get_dashboard_counts()
    lost_items = get_all_items(report_type="lost")
    found_items = get_all_items(report_type="found")
    possible_matches = count_possible_match_pairs(lost_items, found_items)

    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        (col1, "Total Reported Items", counts["total_items"]),
        (col2, "Total Lost Items", counts["lost_items"]),
        (col3, "Total Found Items", counts["found_items"]),
        (col4, "Possible Matches (50%+)", possible_matches),
    ]
    for col, label, value in metrics:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.write("")
    st.subheader("Recently Reported Items")
    recent_items = get_all_items(limit=RECENT_ITEMS_LIMIT)
    if not recent_items:
        st.info(
            "No items reported yet. Use **Report Lost Item** or **Report Found Item** "
            "in the sidebar to submit the first report."
        )
    else:
        for item in recent_items:
            badges = render_item_badges(item)
            st.markdown(
                f"""
                <div class="item-card">
                    <div>
                        {badges}
                        <strong style="color:{THEME_COLORS['navy']};">{_escape(item['item_name'])}</strong>
                    </div>
                    <div style="font-size:0.86rem; color:{THEME_COLORS['text_muted']}; margin-top:0.35rem;">
                        {_escape(item['category'])} | {_escape(item['color'])} |
                        {_escape(item['location'])} | {_escape(item['item_date'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_report_form(report_type: str) -> None:
    """Render a unified lost or found item submission form and show AI matches."""
    is_lost = report_type == "lost"
    title = "Report Lost Item" if is_lost else "Report Found Item"
    action_word = "lost" if is_lost else "found"
    person_label = "Student Name *" if is_lost else "Finder's Name *"

    st.header(title)
    st.write(
        f"Fill in the details of the item you {action_word}. "
        "FindIt AI will automatically search for matching reports in the database."
    )

    with st.form(key=f"report_form_{report_type}", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            item_name = st.text_input("Item Name *", placeholder="e.g., Black Leather Wallet")
            category = st.selectbox("Item Category *", ITEM_CATEGORIES)
            color_choice = st.selectbox("Color *", COMMON_COLORS)
            custom_color = st.text_input(
                "Specify Color (if 'Other' selected)",
                placeholder="e.g., Teal",
            )
            brand = st.text_input("Brand (optional)", placeholder="e.g., Apple, Casio, Hydro Flask")

        with col2:
            location_choice = st.selectbox(f"Location Where {action_word.title()} *", CAMPUS_LOCATIONS)
            custom_location = st.text_input(
                "Specify Location (if 'Other' selected)",
                placeholder="e.g., Auditorium Lobby",
            )
            item_date = st.date_input(
                f"Date When {action_word.title()} *",
                value=date.today(),
                max_value=date.today(),
            )
            reporter_name = st.text_input(person_label, placeholder="Full name")
            contact_info = st.text_input(
                "Contact Information *",
                placeholder="Campus email or phone number",
            )

        description = st.text_area(
            "Description *",
            placeholder=(
                "Describe distinguishing features such as stickers, scratches, "
                "contents, case color, or exact spot."
            ),
            height=110,
        )

        submitted = st.form_submit_button(f"Submit {title.replace('Report ', '')} Report", type="primary")

    session_key = f"last_submitted_{report_type}"

    if submitted:
        final_color = custom_color.strip() if color_choice == "Other" else color_choice
        final_location = custom_location.strip() if location_choice == "Other" else location_choice

        # Validate required fields cleanly before inserting
        errors = []
        if not item_name.strip():
            errors.append("Item Name is required.")
        if not final_color:
            errors.append("Color is required (please specify if 'Other' is selected).")
        if not final_location:
            errors.append("Location is required (please specify if 'Other' is selected).")
        if len(description.strip()) < 3:
            errors.append("Please enter a short Description (at least 3 characters).")
        if not reporter_name.strip():
            errors.append(f"{person_label.replace(' *', '')} is required.")
        if not contact_info.strip():
            errors.append("Contact Information is required.")

        if errors:
            for err in errors:
                st.error(err)
            return

        payload = {
            "report_type": report_type,
            "item_name": item_name.strip(),
            "category": category,
            "color": final_color,
            "brand": brand.strip(),
            "location": final_location,
            "item_date": item_date.isoformat(),
            "description": description.strip(),
            "reporter_name": reporter_name.strip(),
            "contact_info": contact_info.strip(),
        }

        success, item_id, message = insert_item(payload)
        if not success:
            st.warning(message)
            if item_id is not None:
                existing = get_item_by_id(item_id)
                if existing:
                    st.session_state[session_key] = existing
        else:
            st.success(f"{message} (Record #{item_id})")
            saved_item = get_item_by_id(item_id)
            if saved_item:
                st.session_state[session_key] = saved_item

    if session_key in st.session_state and st.session_state[session_key]:
        st.divider()
        render_match_results_section(st.session_state[session_key])


def render_browse_page() -> None:
    """Display searchable, filterable lost/found listings and match detail view."""
    st.header("Browse Reported Items")
    st.markdown(
        f'<div class="privacy-box">{_escape(PRIVACY_NOTICE)}</div>',
        unsafe_allow_html=True,
    )

    selected_id = st.session_state.get("selected_item_id")
    if selected_id is not None:
        selected_item = get_item_by_id(selected_id)
        if selected_item:
            header_col, close_col = st.columns([4.5, 1])
            with header_col:
                st.subheader(f"Selected Item Details: {selected_item['item_name']}")
            with close_col:
                if st.button("Close Details", use_container_width=True):
                    st.session_state.pop("selected_item_id", None)
                    st.rerun()

            role_label = "Student Name" if selected_item["report_type"] == "lost" else "Finder's Name"
            detail_cols = st.columns(2)
            with detail_cols[0]:
                st.write(f"**Report Type:** {selected_item['report_type'].title()}")
                st.write(f"**Category:** {selected_item['category']}")
                st.write(f"**Color:** {selected_item['color']}")
                st.write(f"**Brand:** {selected_item['brand'] or 'Not specified'}")
            with detail_cols[1]:
                st.write(f"**Location:** {selected_item['location']}")
                st.write(f"**Date:** {selected_item['item_date']}")
                st.write(f"**{role_label}:** {selected_item['reporter_name']}")
                st.write(f"**Contact Info:** {selected_item['contact_info']}")

            st.write(f"**Description:** {selected_item['description']}")
            st.markdown(
                f'<div class="privacy-box">{_escape(PRIVACY_NOTICE)}</div>',
                unsafe_allow_html=True,
            )

            render_match_results_section(selected_item)
            st.divider()

    col1, col2, col3 = st.columns([1.2, 1.2, 1.6])
    with col1:
        type_filter_label = st.selectbox("Item Type", ["All Items", "Lost Items", "Found Items"])
    with col2:
        category_filter = st.selectbox("Filter by Category", ["All"] + ITEM_CATEGORIES)
    with col3:
        search_query = st.text_input("Search by Item Name or Brand", placeholder="e.g., Wallet, Casio, Charger")

    type_map = {"All Items": None, "Lost Items": "lost", "Found Items": "found"}
    items = get_all_items(
        report_type=type_map[type_filter_label],
        category=category_filter,
        search_query=search_query,
    )

    st.caption(f"Showing {len(items)} item(s). Select an item to view contact details and AI matches.")

    if not items:
        st.info("No items match your current filters.")
    else:
        for item in items:
            badges = render_item_badges(item)
            brand_info = f" | Brand: {_escape(item['brand'])}" if item.get("brand") else ""

            card_col, btn_col = st.columns([4.2, 1.3])
            with card_col:
                st.markdown(
                    f"""
                    <div class="item-card">
                        <div>
                            {badges}
                            <strong style="font-size:1.03rem; color:{THEME_COLORS['navy']};">
                                {_escape(item['item_name'])}
                            </strong>
                        </div>
                        <div style="font-size:0.86rem; color:{THEME_COLORS['text_muted']}; margin-top:0.3rem;">
                            Category: <strong>{_escape(item['category'])}</strong> |
                            Color: <strong>{_escape(item['color'])}</strong>{brand_info} |
                            Location: <strong>{_escape(item['location'])}</strong> |
                            Date: <strong>{_escape(item['item_date'])}</strong>
                        </div>
                        <div style="font-size:0.9rem; margin-top:0.4rem;">
                            {_escape(item['description'])}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with btn_col:
                st.write("")
                if st.button("Details & Matches", key=f"select_item_{item['id']}", use_container_width=True):
                    st.session_state["selected_item_id"] = item["id"]
                    st.rerun()


def main() -> None:
    """Configure page layout, initialize database, and route sidebar navigation."""
    st.set_page_config(
        page_title=f"{APP_NAME} — {APP_SUBTITLE}",
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_database()
    inject_custom_styles()

    with st.sidebar:
        st.markdown(f"## {APP_ICON} {APP_NAME}")
        st.caption(APP_SUBTITLE)
        st.divider()
        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Report Lost Item",
                "Report Found Item",
                "Browse Items",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("**AI Matching Weights**")
        st.caption(
            f"Category {MATCH_WEIGHTS['category']}% • "
            f"Color {MATCH_WEIGHTS['color']}% • "
            f"Location {MATCH_WEIGHTS['location']}% • "
            f"Date {MATCH_WEIGHTS['date']}% • "
            f"Description {MATCH_WEIGHTS['description']}%"
        )

    if page == "Dashboard":
        render_dashboard_page()
    elif page == "Report Lost Item":
        render_report_form("lost")
    elif page == "Report Found Item":
        render_report_form("found")
    elif page == "Browse Items":
        render_browse_page()


if __name__ == "__main__":
    main()
