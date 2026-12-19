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

PAGE_META = {
    "Overview": ("FARM INTELLIGENCE", "Your farm, at a glance", "Monitor plant health, recent AI activity and the actions that need attention."),
    "My Plants": ("CROP MANAGEMENT", "Your plant registry", "Organize crops, locations and planting records in one place."),
    "Disease Detection": ("AI DIAGNOSTICS", "Plant disease screening", "Upload a clear leaf photo to review model predictions and visual analysis."),
    "Recovery Tracker": ("PLANT MONITORING", "Recovery timeline", "Compare observations over time using consistent photos and measurements."),
    "Farmer Help": ("FIELD SUPPORT", "Farmer support centre", "Weather information, crop-risk guidance and AI-assisted help in one workspace."),
    "Backup & Restore": ("DATA MANAGEMENT", "Backup and restore", "Keep your PlantGuard records portable with JSON export and restore tools."),
    "About & Limitations": ("PROJECT INFORMATION", "About PlantGuard AI", "Understand the platform, model scope and responsible-use limitations."),
}


def sidebar_nav():
    """Premium PlantGuard navigation without changing page routing."""
    st.sidebar.markdown(
        """
        <div style="padding:22px 12px 18px;margin-bottom:8px;">
          <div style="display:flex;align-items:center;gap:11px;">
            <div style="width:42px;height:42px;border-radius:13px;background:linear-gradient(145deg,#4fc477,#17633b);display:flex;align-items:center;justify-content:center;font-size:23px;box-shadow:0 8px 22px #061b10;">✦</div>
            <div>
              <div style="font-size:21px;font-weight:800;letter-spacing:-.5px;color:#f3fff5;">PlantGuard <span style="color:#80d99a;">AI</span></div>
              <div style="font-size:11px;color:#a7c8b0;letter-spacing:1.1px;text-transform:uppercase;">Crop intelligence platform</div>
            </div>
          </div>
          <div style="margin-top:17px;padding:10px 12px;border:1px solid rgba(139,210,157,.18);border-radius:12px;background:rgba(255,255,255,.035);font-size:12px;color:#b8d4bf;">
            AI-powered plant health workspace
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.markdown(
        '<div style="padding:5px 12px 8px;color:#82c995;font-size:10px;font-weight:800;letter-spacing:1.5px;">WORKSPACE</div>',
        unsafe_allow_html=True,
    )
    return st.sidebar.radio(
        "WORKSPACE",
        PAGES,
        label_visibility="collapsed",
    )


def page_header(page):
    eyebrow, title, description = PAGE_META.get(
        page,
        ("PLANTGUARD AI", page, "Plant health monitoring workspace.")
    )
    st.markdown(
        f"""
        <div class="pg-page-hero">
          <div class="pg-eyebrow">{eyebrow}</div>
          <div class="pg-page-title">{title}</div>
          <p class="pg-page-subtitle">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
