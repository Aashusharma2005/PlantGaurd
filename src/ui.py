
import streamlit as st

PAGES = [
    "Overview",
    "My Plants",
    "Disease Detection",
    "Recovery Tracker",
    "Farmer Help",
    "Backup & Restore",
    "About & Limitations",
]


def sidebar_nav():
    """PlantGuard sidebar navigation."""

    st.sidebar.markdown(
        """
        <div style="
            padding: 18px 10px;
            margin-bottom: 12px;
        ">
            <div style="font-size: 36px;">🌿</div>
            <h2 style="
                color: #26734a;
                margin: 5px 0;
                font-size: 25px;
            ">PlantGuard AI</h2>
            <p style="
                color: #66806e;
                font-size: 13px;
                margin: 0;
            ">Plant health monitoring platform</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.divider()

    st.sidebar.markdown(
        """
        <p style="
            color: #66806e;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1px;
        ">NAVIGATION</p>
        """,
        unsafe_allow_html=True,
    )

    return st.sidebar.radio(
        "NAVIGATION",
        PAGES,
        label_visibility="collapsed",
    )


def page_header(page):

    descriptions = {
        "Overview":
            "A clear view of your plants, scans and pending actions.",

        "My Plants":
            "Register crops and review each plant's activity.",

        "Disease Detection":
            "Screen a leaf image with the trained AI model.",

        "Recovery Tracker":
            "Track daily photos and compare experimental estimates over time.",

        "Farmer Help":
            "Weather, crop advisories, assistant and expert support.",

        "Backup & Restore":
            "Keep your PlantGuard records safe and portable.",

        "About & Limitations":
            "Understand the system, model scope and responsible use.",
    }

    st.title(f"🌱 {page}")

    st.caption(
        descriptions.get(
            page,
            "PlantGuard AI plant health support."
        )
    )
