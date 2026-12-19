import streamlit as st
from pathlib import Path
from collections import Counter
from datetime import date, datetime

from src.storage import (
    load_data,
    save_data,
    add_record,
    backup_json,
    restore_json,
    save_treatment_photo
)

from src.features import (
    weather_panel,
    risk_alerts,
    farmer_assistant,
    advisory_panel,
    expert_support
)

from src.pipeline import analyze_image
from src.ui import sidebar_nav, page_header
from src.gemini_assistant import render_farmer_assistant



# ==========================================
# IMAGE QUALITY + BILINGUAL + SPEECH HELPERS
# ==========================================
import json
import base64
import streamlit.components.v1 as components
from io import BytesIO
from PIL import Image
import numpy as np

def show_image(image, caption="", width=700):
    """Render images inline as base64 to avoid Streamlit media-file serving issues."""
    if image is None:
        st.warning("Image data is unavailable.")
        return

    try:
        if isinstance(image, (bytes, bytearray)):
            pil_image = Image.open(BytesIO(image)).convert("RGB")
        elif isinstance(image, Image.Image):
            pil_image = image.convert("RGB")
        else:
            arr = np.asarray(image)
            if arr.dtype == np.bool_:
                arr = arr.astype(np.uint8) * 255
            elif np.issubdtype(arr.dtype, np.floating):
                if arr.size and np.nanmax(arr) <= 1.0:
                    arr = arr * 255.0
                arr = np.nan_to_num(arr)
                arr = np.clip(arr, 0, 255).astype(np.uint8)
            else:
                arr = np.clip(arr, 0, 255).astype(np.uint8)

            if arr.ndim == 2:
                pil_image = Image.fromarray(arr, mode="L")
            elif arr.ndim == 3 and arr.shape[-1] in (3, 4):
                pil_image = Image.fromarray(arr)
            else:
                raise ValueError(f"Unsupported image shape: {arr.shape}")

        buffer = BytesIO()
        pil_image.save(buffer, format="PNG")
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        safe_caption = (caption or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        st.markdown(
            f'<div style="margin:8px 0 16px 0;">'
            f'<img src="data:image/png;base64,{encoded}" '
            f'style="display:block;width:100%;max-width:{int(width)}px;height:auto;'
            f'object-fit:contain;border-radius:12px;" />'
            f'<div style="font-size:0.9rem;margin-top:6px;color:#e8f6eb;">{safe_caption}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    except Exception as exc:
        st.error(f"Could not render image: {exc}")


def image_quality_report(raw):
    im = Image.open(BytesIO(raw)).convert("RGB")
    gray = np.asarray(im.convert("L"), dtype=np.float32)
    brightness, contrast = float(gray.mean()), float(gray.std())
    lap = (-4*gray + np.roll(gray,1,0) + np.roll(gray,-1,0)
           + np.roll(gray,1,1) + np.roll(gray,-1,1))
    sharpness = float(lap.var())
    score, tips = 100.0, []
    if brightness < 45:
        score -= 25
        tips.append(("Photo is too dark. Retake in brighter natural light.",
                     "Photo bahut dark hai. Achhi natural light mein dobara photo lein."))
    elif brightness > 220:
        score -= 20
        tips.append(("Photo is overexposed. Avoid harsh direct sunlight.",
                     "Photo mein roshni bahut zyada hai. Tez seedhi dhoop se bachein."))
    if contrast < 24:
        score -= 20
        tips.append(("Low contrast. Separate the leaf clearly from the background.",
                     "Contrast kam hai. Patti ko background se alag aur saaf rakhein."))
    if sharpness < 45:
        score -= 30
        tips.append(("Image may be blurry. Hold the phone steady and refocus.",
                     "Photo dhundhli ho sakti hai. Phone sthir rakhein aur focus karein."))
    if min(im.size) < 256:
        score -= 25
        tips.append(("Resolution is low. Upload a larger, closer photo.",
                     "Resolution kam hai. Badi aur paas se li gayi photo upload karein."))
    if not tips:
        tips.append(("Photo quality looks suitable for a preliminary scan.",
                     "Photo ki quality prarambhik scan ke liye theek lag rahi hai."))
    return {"score":max(0,min(100,score)), "width":im.width, "height":im.height,
            "brightness":brightness, "contrast":contrast, "sharpness":sharpness, "tips":tips}

def pg_text(en, hi, language):
    return hi if language == "Hindi" else en

def pg_speak(text, language):
    lang = "hi-IN" if language == "Hindi" else "en-IN"
    safe = json.dumps(str(text), ensure_ascii=False)
    components.html(f"""
    <button onclick="pgSpeakNow()" style="background:#1d7846;color:white;border:1px solid #75c88d;border-radius:10px;padding:9px 16px;font-weight:700;cursor:pointer">🔊 Listen / सुनें</button>
    <script>
    function pgSpeakNow(){{
      if(!('speechSynthesis' in window)){{alert('Speech is not supported in this browser.');return;}}
      window.speechSynthesis.cancel();
      const u=new SpeechSynthesisUtterance({safe}); u.lang='{lang}'; u.rate=0.92;
      window.speechSynthesis.speak(u);
    }}
    </script>""", height=48)

def pg_severity(area, language):
    if area is None: return pg_text("Unavailable","उपलब्ध नहीं",language)
    if area < 10: return pg_text("Mild","हल्का",language)
    if area < 25: return pg_text("Moderate","मध्यम",language)
    return pg_text("Severe","गंभीर",language)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PlantGuard AI",
    page_icon="🌿",
    layout="wide"
)

st.markdown("""
<style>
:root {
  --pg-bg: #071710;
  --pg-panel: rgba(17, 43, 30, .82);
  --pg-panel-strong: #102b1d;
  --pg-border: rgba(132, 190, 145, .22);
  --pg-green: #55c27a;
  --pg-green-bright: #8be0a4;
  --pg-text: #edf8ef;
  --pg-muted: #a7c0ad;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
  background:
    radial-gradient(ellipse at 12% 0%, rgba(39, 112, 69, .34), transparent 38%),
    radial-gradient(ellipse at 92% 18%, rgba(27, 87, 57, .20), transparent 32%),
    var(--pg-bg) !important;
  color: var(--pg-text) !important;
}
.block-container {max-width: 1480px; padding-top: 1.25rem; padding-bottom: 3rem;}
[data-testid="stHeader"] {background: rgba(7, 23, 16, .88) !important;}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {
  background: linear-gradient(180deg, #102e20 0%, #091b13 100%) !important;
  border-right: 1px solid var(--pg-border);
}
[data-testid="stSidebar"] * {color: var(--pg-text) !important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  border-radius: 11px; padding: 7px 10px; margin: 2px 0;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background: rgba(85, 194, 122, .12);
}
h1,h2,h3,h4,h5,h6 {color: #f2fff4 !important; letter-spacing: -.025em;}
.stApp p, .stApp li, .stApp label, .stApp [data-testid="stMarkdownContainer"] {color: #dceee1;}
small, [data-testid="stCaptionContainer"] {color: var(--pg-muted) !important;}
hr {border-color: var(--pg-border) !important;}
div[data-testid="stMetric"] {
  background: linear-gradient(145deg, rgba(27, 68, 45, .96), rgba(13, 37, 25, .96)) !important;
  border: 1px solid var(--pg-border) !important;
  border-radius: 18px !important;
  padding: 18px 18px 16px !important;
  box-shadow: 0 10px 28px rgba(0,0,0,.12);
}
div[data-testid="stMetric"] label {color: #b7d1bd !important; font-size: .83rem !important;}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {color: #f4fff5 !important; font-weight: 700;}
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {font-size: .8rem;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"] {
  background: var(--pg-panel) !important;
  border: 1px solid var(--pg-border) !important;
  border-radius: 17px !important;
}
[data-testid="stExpander"] summary {color: var(--pg-text) !important;}
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
  border-radius: 12px !important; border: 1px solid rgba(115, 215, 145, .48) !important;
  background: linear-gradient(115deg, #25834b, #17643a) !important;
  color: #fff !important; font-weight: 650 !important; min-height: 2.55rem;
  box-shadow: 0 5px 16px rgba(13, 89, 45, .18);
  transition: transform .15s ease, filter .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  filter: brightness(1.12); transform: translateY(-1px);
}
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input, [data-testid="stDateInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  background: #0d281b !important; color: #f1fff4 !important;
  border: 1px solid rgba(132, 190, 145, .35) !important; border-radius: 11px !important;
}
[data-testid="stFileUploader"] {
  background: rgba(15, 43, 29, .72) !important;
  border: 1px dashed rgba(113, 205, 139, .58) !important;
  border-radius: 16px !important; padding: 10px !important;
}
[data-testid="stFileUploader"] button {
  background: #1d7042 !important; color: white !important; border-radius: 9px !important;
}
[data-testid="stAlert"], div[data-baseweb="notification"] {
  background: rgba(21, 57, 38, .92) !important; color: #effff2 !important;
  border: 1px solid var(--pg-border) !important; border-radius: 14px !important;
}
[data-testid="stAlert"] * , div[data-baseweb="notification"] * {color: #effff2 !important;}
[data-baseweb="popover"] *, [data-baseweb="menu"] *, [role="listbox"] *, [role="option"] {
  background-color: #153b28 !important; color: #effff2 !important;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--pg-border) !important; border-radius: 14px !important; overflow: hidden;
}
[data-testid="stPlotlyChart"], [data-testid="stVegaLiteChart"],
[data-testid="stLineChart"], [data-testid="stAreaChart"], [data-testid="stPyplot"] {
  background: rgba(13, 37, 25, .78) !important; border: 1px solid var(--pg-border) !important;
  border-radius: 16px !important; padding: 8px !important;
}
[data-testid="stProgress"] > div > div {background: #245c3b !important; border-radius: 99px;}
[data-testid="stProgress"] > div > div > div {background: linear-gradient(90deg,#3ca765,#91dfa6) !important;}
.pg-page-hero {
  padding: 24px 26px; margin: 4px 0 22px; border-radius: 22px;
  background: linear-gradient(115deg, rgba(25,79,49,.92), rgba(13,40,27,.82));
  border: 1px solid rgba(130,196,145,.25);
  box-shadow: 0 16px 40px rgba(0,0,0,.16);
}
.pg-eyebrow {color:#91dba5; font-size:.73rem; font-weight:750; letter-spacing:.14em; text-transform:uppercase;}
.pg-page-title {font-size:clamp(1.75rem,3vw,2.45rem); line-height:1.12; font-weight:800; margin:7px 0 8px; color:#f4fff5;}
.pg-page-subtitle {font-size:.96rem; color:#b7d2be; margin:0;}
.pg-section-label {color:#8ed9a2; font-size:.72rem; letter-spacing:.12em; font-weight:750; text-transform:uppercase;}
@media (max-width: 700px) {
  .block-container {padding-left: 1rem; padding-right: 1rem;}
  .pg-page-hero {padding: 19px; border-radius: 17px;}
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE HELPERS
# ==========================================

def db_load():

    db = load_data()

    for key in (
        "plants",
        "scans",
        "reminders",
        "treatments",
        "recovery_logs"
    ):
        db.setdefault(key, [])

    return db


def plant_map(plants):

    return {
        f'{p.get("name", "Plant")} ({p.get("crop", "Unknown crop")})': p
        for p in plants
    }


def photo_exists(path):

    return bool(path and Path(path).is_file())


# ==========================================
# NAVIGATION
# ==========================================

db = db_load()

page = sidebar_nav()
with st.sidebar:
    st.markdown("---")
    language = st.selectbox("Language / भाषा", ["English", "Hindi"], key="pg_language")
page_header(page)


# ==========================================
# 1. HOME DASHBOARD
# ==========================================

if page == "Overview":

    plants = db["plants"]
    scans = db["scans"]

    reminders = [
        r for r in db["reminders"]
        if not r.get("done")
    ]

    healthy = [
        s for s in scans
        if "healthy" in str(s.get("label", "")).lower()
    ]

    diseased = [
        s for s in scans
        if s.get("label")
        and "healthy" not in str(s.get("label", "")).lower()
    ]

    st.subheader("Farm overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Registered plants", len(plants))
    c2.metric("AI scans", len(scans))
    c3.metric("Disease scans", len(diseased))
    c4.metric("Pending reminders", len(reminders))

    st.info(
        "PlantGuard provides preliminary AI-assisted information. "
        "Confirm diagnosis and treatment with an agricultural expert."
    )

    # Prominent Gemini-powered farmer assistant.
    # Uses the latest available scan when one exists; otherwise it works
    # as a general agriculture-help assistant.
    st.divider()
    render_farmer_assistant(
        analysis=st.session_state.get("last_result")
    )
    st.divider()

    left, right = st.columns(2)

    with left:

        st.markdown("#### Plant health summary")

        x, y = st.columns(2)

        x.metric("Healthy scans", len(healthy))
        y.metric("Disease scans", len(diseased))

        if scans:

            st.progress(
                len(healthy) / len(scans),
                text=f"Healthy scan share: {len(healthy)/len(scans)*100:.1f}%"
            )

    with right:

        st.markdown("#### Recent scans")

        if scans:

            st.dataframe(
                list(reversed(scans[-5:])),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.caption("No scans recorded yet.")

    st.markdown("#### Disease analytics")

    if diseased:

        counts = Counter(
            str(s.get("label", "Unknown"))
            for s in diseased
        )

        st.bar_chart(
            {
                "Disease": list(counts),
                "Scans": list(counts.values())
            },
            x="Disease",
            y="Scans"
        )

    else:

        st.caption("No disease-positive scans recorded.")

    st.markdown("#### Registered plants")

    if plants:

        st.dataframe(
            plants,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Register your first plant from My Plants.")

    st.markdown("#### Pending reminders")

    for item in reminders[:6]:

        st.warning(
            f'{item.get("plant", "Plant")} · '
            f'{item.get("due", "Date not set")} · '
            f'{item.get("note", "Follow-up")}'
        )

    if not reminders:

        st.success("No pending reminders.")

    st.divider()

    st.markdown("#### Weather and crop risk")

    weather_panel()
    risk_alerts(db)


# ==========================================
# 2. MY PLANTS
# ==========================================

elif page == "My Plants":

    db = db_load()

    with st.form("plant_form"):

        st.subheader("Register a plant")

        name = st.text_input("Plant name / nickname")

        crop = st.text_input(
            "Crop type (e.g. tomato, potato)"
        )

        location = st.text_input("Farm / location")

        planted = st.date_input(
            "Planting date",
            value=date.today()
        )

        submit = st.form_submit_button(
            "Save plant",
            type="primary"
        )

    if submit:

        if not name.strip() or not crop.strip():

            st.error("Plant name and crop type are required.")

        else:

            add_record(
                "plants",
                {
                    "name": name.strip(),
                    "crop": crop.strip(),
                    "location": location.strip(),
                    "planted": str(planted)
                }
            )

            st.success("Plant registered.")
            st.rerun()

    db = db_load()

    plants = db["plants"]

    st.divider()

    st.subheader("Your plants")

    if plants:

        st.dataframe(
            plants,
            use_container_width=True,
            hide_index=True
        )

        opts = plant_map(plants)

        choice = st.selectbox(
            "View plant activity",
            list(opts)
        )

        p = opts[choice]

        pname = p.get("name", "")

        related = [
            s for s in db["scans"]
            if str(s.get("plant", "")).split(" (")[0] == pname
            or s.get("plant") == choice
        ]

        logs = [
            x for x in db["recovery_logs"]
            if (
                p.get("id")
                and x.get("plant_id") == p.get("id")
            )
            or x.get("plant") == pname
        ]

        a, b = st.columns(2)

        a.metric("Recorded scans", len(related))
        b.metric("Recovery entries", len(logs))

        if related:

            st.dataframe(
                list(reversed(related)),
                use_container_width=True,
                hide_index=True
            )

    else:

        st.info("No plants registered yet.")


# ==========================================
# 3. DISEASE DETECTION
# ==========================================

elif page == "Disease Detection":

    db = db_load()

    st.subheader("AI disease screening")

    choices = ["Unlinked"] + list(
        plant_map(db["plants"])
    )

    plant = st.selectbox(
        "Associate this scan with a plant",
        choices
    )

    if plant != "Unlinked":
        selected_plant = plant_map(db["plants"])[plant]
        with st.expander("🌱 Selected plant details", expanded=True):
            p1, p2, p3 = st.columns(3)
            p1.metric("Plant name", selected_plant.get("name", "Plant"))
            p2.metric("Crop", selected_plant.get("crop", "Unknown"))
            p3.metric("Location", selected_plant.get("location", "Not set"))
            st.caption(f'Planting date: {selected_plant.get("planted", "Not recorded")}')

    uploaded = st.file_uploader(
        "Upload a clear leaf image",
        type=["jpg", "jpeg", "png"],
        key="disease_upload"
    )

    if uploaded:

        raw = uploaded.getvalue()

        show_image(raw, caption="Uploaded leaf photo", width=360)
        quality = image_quality_report(raw)
        st.session_state["pg_last_quality"] = quality
        st.markdown("### 📷 Image Quality")
        q1, q2, q3, q4 = st.columns(4)
        q1.metric("Quality score", f'{quality["score"]:.0f}/100')
        q2.metric("Resolution", f'{quality["width"]} × {quality["height"]}')
        q3.metric("Brightness", f'{quality["brightness"]:.0f}/255')
        q4.metric("Contrast", f'{quality["contrast"]:.1f}')
        for en_tip, hi_tip in quality["tips"]:
            st.caption("• " + pg_text(en_tip, hi_tip, language))
        quality_speech = ("Image quality score is " + str(round(quality["score"])) +
                          " out of 100. " + " ".join(t[0] for t in quality["tips"])
                          if language == "English" else
                          "Image quality score " + str(round(quality["score"])) +
                          " mein se 100 hai. " + " ".join(t[1] for t in quality["tips"]))
        pg_speak(quality_speech, language)

        if st.button("Analyze image", type="primary"):

            try:

                with st.spinner("Analyzing image..."):

                    result = analyze_image(raw)

                st.session_state["last_result"] = result
                st.session_state["last_image"] = raw
                st.session_state["last_plant"] = plant
                st.session_state["last_scan_saved"] = False

            except Exception as e:

                st.error(f"Analysis failed: {e}")

    result = st.session_state.get("last_result")

    if result:

        st.divider()

        label = result.get("label", "Unknown")
        conf = result.get("confidence")
        linked_plant = st.session_state.get("last_plant", "Unlinked")
        plant_record = plant_map(db_load()["plants"]).get(linked_plant) if linked_plant != "Unlinked" else None

        st.markdown("## 🌿 Plant & Disease Identification")
        if plant_record:
            st.markdown(f'**Plant:** {plant_record.get("name", "Plant")} · **Crop:** {plant_record.get("crop", "Unknown")}')
            st.caption(f'Farm / location: {plant_record.get("location", "Not recorded")}')
        else:
            st.markdown("**Plant:** " + pg_text("Not linked to a registered plant", "Kisi registered plant se link nahi hai", language))

        st.subheader(f"Prediction: {label}")
        area = result.get("affected_area", result.get("severity"))
        c1, c2, c3 = st.columns(3)
        c1.metric("Disease / class", label if conf is not None else "Unavailable")
        c2.metric("AI confidence", f"{float(conf)*100:.1f}%" if conf is not None else "Unavailable")
        c3.metric("Area affected", f"{float(area):.1f}%" if area is not None else "Unavailable")

        # Severity is derived from the segmentation model's affected-area estimate.
        # It must not be hidden just because the classifier failed.
        if area is not None:
            st.metric("Severity stage", pg_severity(float(area), language))
            st.caption("Prototype guide: under 10% Mild · 10–24.9% Moderate · 25%+ Severe. This is not a validated agronomic severity scale.")
        else:
            st.info("Severity stage unavailable because the segmentation model did not return a usable lesion mask.")

        if conf is None:
            st.error(
                "Disease class and confidence are unavailable because the classifier did not produce a prediction. "
                "Check that models/classifier.keras and models/class_names.json exist in your project folder, "
                "and that the model architecture and preprocessing match the training setup."
            )
            if result.get("error"):
                with st.expander("Show classifier error"):
                    st.code(str(result["error"]))
        else:
            st.warning(result.get("message", "AI prediction is preliminary. Confirm with an agricultural expert."))

        st.markdown("### 🖼️ AI Visual Analysis")
        original_image = result.get("original")
        if original_image is None:
            try:
                original_image = np.asarray(Image.open(BytesIO(st.session_state.get("last_image", b""))).convert("RGB"))
            except Exception:
                original_image = None
        overlay = result.get("overlay")
        left, right = st.columns(2)
        if original_image is not None:
            show_image(original_image, caption="Original plant / leaf image", width=650)
        if overlay is not None:
            show_image(overlay, caption="Disease area highlighted in red", width=650)
        else:
            right.info("Segmentation overlay unavailable. Check that the trained segmentation model returns a lesion mask.")

        if result.get("gradcam") is not None:
            show_image(result["gradcam"], caption="Grad-CAM — regions influencing the classifier", width=900)
        else:
            st.info("Grad-CAM unavailable. It needs a compatible trained CNN with an accessible convolution layer.")
        if result.get("mask") is not None:
            with st.expander("View raw segmentation mask"):
                show_image(result["mask"], caption="Raw affected-region mask", width=650)

        st.markdown("### 🩺 Treatment & Recovery Guidance")
        advice = result.get("recommendation", "Confirm diagnosis with a local agricultural expert.")
        advice_hi = result.get("recommendation_hi", advice)
        shown_advice = advice if language == "English" else advice_hi
        st.write(shown_advice)

        # Practical prevention steps based on the predicted class.
        # These are field-hygiene suggestions, not a substitute for expert diagnosis.
        disease_key = str(label).lower().replace("_", " ").replace("-", " ")
        prevention = None

        if "healthy" in disease_key:
            prevention = {
                "en": [
                    "Keep checking both sides of leaves every few days, especially new growth.",
                    "Water near the soil in the morning; avoid keeping foliage wet overnight.",
                    "Keep weeds and fallen, diseased leaves away from the crop.",
                    "Use clean tools and avoid moving from infected plants to healthy plants without cleaning them."
                ],
                "hi": [
                    "Har kuch din mein pattiyon ke dono taraf dekhein, khaaskar nayi pattiyon par.",
                    "Subah mitti ke paas paani dein; raat bhar pattiyon ko geela na rakhein.",
                    "Khet se weeds aur giri hui ya rog-grast pattiyan hataate rahein.",
                    "Saaf tools ka use karein aur rog-grast paudhe ke baad tools saaf kiye bina healthy paudhon par kaam na karein."
                ]
            }
        elif any(x in disease_key for x in ("early blight", "late blight", "leaf mold", "mildew", "rust", "leaf spot", "bacterial spot", "anthracnose", "scab")):
            prevention = {
                "en": [
                    "Remove badly affected leaves and fallen infected plant debris; do not leave them in the field.",
                    "Water at the base of the plant in the morning. Avoid overhead watering and long periods of leaf wetness.",
                    "Give plants enough spacing and keep the canopy open so leaves dry faster after dew or rain.",
                    "Clean pruning tools between plants and avoid handling wet plants.",
                    "Check nearby plants regularly. If symptoms spread, take a fresh sample to your local KVK or agriculture officer before choosing a spray."
                ],
                "hi": [
                    "Bahut zyada prabhavit pattiyon aur gire hue rog-grast paudhon ke avshesh hata dein; unhe khet mein na chhodein.",
                    "Subah paudhe ki jad ke paas paani dein. Upar se paani dene aur pattiyon ko lambe samay tak geela rakhne se bachein.",
                    "Paudhon ke beech uchit doori rakhein aur ghani pattiyon ko halka khula rakhein, taaki pattiyan jaldi sookhein.",
                    "Paudhon ke beech pruning tools saaf karein aur geele paudhon ko chhoone se bachein.",
                    "Aas-paas ke paudhon ko bhi dekhein. Lakshan badhein to spray chunne se pehle sample najdeeki KVK ya krishi adhikari ko dikhayein."
                ]
            }
        else:
            prevention = {
                "en": [
                    "Remove only clearly diseased plant parts with clean tools; avoid damaging healthy growth.",
                    "Keep the crop area weed-free and remove fallen plant debris.",
                    "Water at the soil level in the morning and avoid excess irrigation.",
                    "Monitor nearby plants for similar symptoms. Confirm the disease with a local agriculture expert before using any pesticide or fungicide."
                ],
                "hi": [
                    "Saaf tools se sirf spasht roop se rog-grast hisson ko hataayein; healthy nayi growth ko nuksan na pahunchayein.",
                    "Fसल ke aas-paas weeds aur gire hue paudhon ke avshesh hataate rahein.",
                    "Subah mitti ke paas paani dein aur zarurat se zyada sinchai na karein.",
                    "Aas-paas ke paudhon mein bhi aise lakshan dekhein. Koi pesticide ya fungicide use karne se pehle local krishi visheshagya se rog ki pushti karayein."
                ]
            }

        st.markdown("### 🌱 Prevention & Field Care")
        prevention_steps = prevention["en"] if language == "English" else prevention["hi"]
        for step in prevention_steps:
            st.markdown(f"- {step}")
        st.caption(
            "Use pesticides or fungicides only after confirming the disease and following the product label and local agricultural guidance."
            if language == "English" else
            "Pesticide ya fungicide ka use rog ki pushti ke baad hi karein aur product label aur sthaniya krishi salah ka paalan karein."
        )

        pg_speak(shown_advice, language)
        pg_speak(label + ". " + str(result.get("message", "")), language)

        if not st.session_state.get("last_scan_saved", False):

            if st.button("Save scan to history"):

                add_record(
                    "scans",
                    {
                        "plant": st.session_state.get(
                            "last_plant", "Unlinked"
                        ),
                        "label": result.get("label"),
                        "confidence": conf,
                        "severity": area,
                        "affected_area": area,
                        "severity_stage": pg_severity(area, "English"),
                        "image_quality_score": st.session_state.get("pg_last_quality", {}).get("score"),
                        "timestamp": result.get("timestamp")
                    }
                )

                st.session_state["last_scan_saved"] = True

                st.success("Scan saved.")
                st.rerun()

        else:

            st.success("This scan is already saved.")


# ==========================================
# 4. RECOVERY TRACKER
# ==========================================

elif page == "Recovery Tracker":

    db = db_load()

    plants = db["plants"]

    st.subheader("Daily AI recovery tracking")

    st.caption(
        "Use photos of the same plant/leaf with similar angle, "
        "distance and lighting for more meaningful comparisons."
    )

    if not plants:

        st.info("Register a plant in My Plants first.")

    else:

        opts = plant_map(plants)

        choice = st.selectbox(
            "Select plant",
            list(opts),
            key="recovery_plant"
        )

        plant = opts[choice]

        pid = plant.get("id")
        pname = plant.get("name", "Plant")

        logs = [
            x for x in db["recovery_logs"]
            if (
                pid and x.get("plant_id") == pid
            )
            or (
                not pid and x.get("plant") == pname
            )
        ]

        logs.sort(
            key=lambda x: (
                x.get("day_number", 0),
                x.get("date", "")
            )
        )

        if logs:

            a, b, c = st.columns(3)

            a.metric("Photo entries", len(logs))

            b.metric(
                "First day",
                f'Day {logs[0].get("day_number", 0)}'
            )

            c.metric(
                "Latest day",
                f'Day {logs[-1].get("day_number", 0)}'
            )

            measured = [
                x for x in logs
                if isinstance(
                    x.get("affected_area"),
                    (int, float)
                )
            ]

            if measured:

                st.line_chart(
                    [
                        {
                            "Day": f'Day {x.get("day_number", 0)}',
                            "Affected area (%)": float(
                                x["affected_area"]
                            )
                        }
                        for x in measured
                    ],
                    x="Day",
                    y="Affected area (%)"
                )

                if len(measured) > 1:

                    change = (
                        float(measured[-2]["affected_area"])
                        - float(measured[-1]["affected_area"])
                    )

                    if change > 0:

                        st.success(
                            f"Affected area decreased by "
                            f"{change:.1f} percentage points."
                        )

                    elif change < 0:

                        st.warning(
                            f"Affected area increased by "
                            f"{abs(change):.1f} percentage points."
                        )

                    else:

                        st.info("No change in measured affected area.")

            else:

                st.info(
                    "No AI affected-area measurements are available yet. "
                    "No recovery percentage is fabricated."
                )

        else:

            st.info(
                "No daily photos saved yet. "
                "Start with Day 0 as the baseline."
            )

        st.divider()

        st.markdown("#### Add daily photo")

        with st.form("daily_recovery_form"):

            day_default = max(
                [
                    int(x.get("day_number", 0))
                    for x in logs
                ],
                default=-1
            ) + 1

            entry_date = st.date_input(
                "Photo date",
                value=date.today()
            )

            day = st.number_input(
                "Day number (baseline = 0)",
                min_value=0,
                max_value=3650,
                value=day_default
            )

            photo = st.file_uploader(
                "Today's plant / leaf photo",
                type=["jpg", "jpeg", "png"],
                key="recovery_photo"
            )

            note = st.text_area(
                "Treatment / observation note (optional)"
            )

            save = st.form_submit_button(
                "Save daily entry",
                type="primary"
            )

        if save:

            if not photo:

                st.error("Please upload a photo.")

            elif any(
                x.get("date") == str(entry_date)
                for x in logs
            ):

                st.error(
                    "An entry for this plant and date already exists."
                )

            else:

                try:

                    raw = photo.getvalue()

                    result = analyze_image(raw)

                    path = save_treatment_photo(
                        raw,
                        photo.name
                    )

                    add_record(
                        "recovery_logs",
                        {
                            "plant_id": pid,
                            "plant": pname,
                            "crop": plant.get("crop"),
                            "date": str(entry_date),
                            "day_number": int(day),
                            "photo_path": path,
                            "affected_area": result.get("severity"),
                            "predicted_label": result.get("label"),
                            "confidence": result.get("confidence"),
                            "treatment_note": note.strip(),
                            "created_at": datetime.now().isoformat(
                                timespec="seconds"
                            )
                        }
                    )

                    st.success("Daily entry saved.")

                    if result.get("severity") is None:

                        st.info(
                            "Photo saved, but AI measurement is unavailable "
                            "until the segmenter is trained and installed."
                        )

                    st.rerun()

                except Exception as e:

                    st.error(f"Could not save entry: {e}")

        db = db_load()

        logs = [
            x for x in db["recovery_logs"]
            if (
                pid and x.get("plant_id") == pid
            )
            or (
                not pid and x.get("plant") == pname
            )
        ]

        logs.sort(
            key=lambda x: (
                x.get("day_number", 0),
                x.get("date", "")
            )
        )

        if logs:

            st.markdown("#### Daily photo timeline")

            for item in reversed(logs):

                with st.expander(
                    f'Day {item.get("day_number", 0)} · '
                    f'{item.get("date", "Date unavailable")}'
                ):

                    a, b = st.columns([1, 2])

                    with a:

                        if photo_exists(item.get("photo_path")):

                            st.image(
                                item["photo_path"],
                                use_container_width=True
                            )

                    with b:

                        st.write(
                            "**AI prediction:**",
                            item.get("predicted_label", "Unavailable")
                        )

                        area = item.get("affected_area")

                        if isinstance(area, (int, float)):

                            st.write(
                                "**Affected area:**",
                                f"{float(area):.1f}%"
                            )

                        else:

                            st.write(
                                "**Affected area:**",
                                "Unavailable — segmentation model not ready"
                            )

                        st.write(
                            "**Note:**",
                            item.get("treatment_note") or "No note"
                        )

                        if item.get("confidence") is not None:

                            st.caption(
                                f'Confidence: '
                                f'{float(item["confidence"])*100:.1f}%'
                            )

            measured = [
                x for x in logs
                if isinstance(
                    x.get("affected_area"),
                    (int, float)
                )
            ]

            if (
                len(measured) > 1
                and float(measured[0]["affected_area"]) > 0
            ):

                recovery = (
                    (
                        float(measured[0]["affected_area"])
                        - float(measured[-1]["affected_area"])
                    )
                    / float(measured[0]["affected_area"])
                ) * 100

                st.metric(
                    "Change from first measured entry",
                    f"{recovery:+.1f}%",
                    help="Derived only from measured segmentation values."
                )

    # TREATMENT RECORDS

    st.divider()

    st.markdown("#### Treatment records and follow-up")

    if plants:

        opts = plant_map(plants)

        tchoice = st.selectbox(
            "Plant for treatment record",
            list(opts),
            key="treatment_plant"
        )

        with st.form("treatment_form"):

            treatment = st.text_area(
                "Treatment / action taken"
            )

            tdate = st.date_input(
                "Treatment date",
                value=date.today()
            )

            nextdate = st.date_input(
                "Next follow-up date",
                value=date.today()
            )

            before = st.file_uploader(
                "Before-treatment photo (optional)",
                type=["jpg", "jpeg", "png"],
                key="before_treat"
            )

            after = st.file_uploader(
                "Follow-up photo (optional)",
                type=["jpg", "jpeg", "png"],
                key="after_treat"
            )

            submit = st.form_submit_button(
                "Save treatment and reminder"
            )

        if submit:

            if not treatment.strip():

                st.error("Enter treatment details.")

            else:

                p = opts[tchoice]

                bp = (
                    save_treatment_photo(
                        before.getvalue(),
                        before.name
                    )
                    if before else None
                )

                ap = (
                    save_treatment_photo(
                        after.getvalue(),
                        after.name
                    )
                    if after else None
                )

                add_record(
                    "treatments",
                    {
                        "plant": tchoice,
                        "plant_id": p.get("id"),
                        "treatment": treatment.strip(),
                        "date": str(tdate),
                        "next_date": str(nextdate),
                        "before_photo": bp,
                        "after_photo": ap
                    }
                )

                add_record(
                    "reminders",
                    {
                        "plant": tchoice,
                        "due": str(nextdate),
                        "note": "Treatment follow-up",
                        "done": False
                    }
                )

                st.success("Treatment and reminder saved.")
                st.rerun()

    for item in reversed(db_load()["treatments"]):

        with st.expander(
            f'{item.get("plant", "Plant")} · '
            f'{item.get("date", "Date unavailable")}'
        ):

            st.write(
                item.get("treatment", "No treatment note")
            )

            a, b = st.columns(2)

            with a:

                if photo_exists(item.get("before_photo")):

                    st.image(
                        item["before_photo"],
                        caption="Before treatment",
                        use_container_width=True
                    )

            with b:

                if photo_exists(item.get("after_photo")):

                    st.image(
                        item["after_photo"],
                        caption="Follow-up",
                        use_container_width=True
                    )

            st.caption(
                f'Next follow-up: {item.get("next_date", "Not set")}'
            )


# ==========================================
# 5. FARMER HELP
# ==========================================

elif page == "Farmer Help":

    tabs = st.tabs([
        "🌦️ Weather & Alerts",
        "💬 Farmer Assistant",
        "📍 Local Advisory",
        "👨‍🌾 Expert Support",
        "🔔 Reminders"
    ])

    with tabs[0]:

        weather_panel()
        risk_alerts(db_load())

    with tabs[1]:

        farmer_assistant()

    with tabs[2]:

        advisory_panel(db_load())

    with tabs[3]:

        expert_support()

    with tabs[4]:

        db = db_load()

        if not db["reminders"]:

            st.info("No reminders available.")

        for i, item in enumerate(db["reminders"]):

            st.write(
                f'{"✅" if item.get("done") else "🔔"} '
                f'{item.get("plant", "Plant")} · '
                f'{item.get("due", "No date")} · '
                f'{item.get("note", "Follow-up")}'
            )

            if (
                not item.get("done")
                and st.button(
                    "Mark completed",
                    key=f'reminder_{item.get("id", i)}'
                )
            ):

                item["done"] = True

                save_data(db)

                st.rerun()


# ==========================================
# 6. BACKUP & RESTORE
# ==========================================

elif page == "Backup & Restore":

    db = db_load()

    st.subheader("Protect your PlantGuard records")

    st.download_button(
        "Download JSON backup",
        backup_json(db),
        file_name="plantguard_backup.json",
        mime="application/json",
        type="primary"
    )

    uploaded = st.file_uploader(
        "Restore from PlantGuard JSON backup",
        type=["json"]
    )

    if uploaded and st.button("Restore backup"):

        try:

            restored = restore_json(
                uploaded.getvalue()
            )

            save_data(restored)

            st.success("Backup restored.")

            st.rerun()

        except Exception as e:

            st.error(f"Could not restore backup: {e}")

    st.caption(
        "Take a backup before replacing or moving project files."
    )


# ==========================================
# 7. ABOUT & LIMITATIONS
# ==========================================

elif page == "About & Limitations":

    st.subheader("About PlantGuard AI")

    st.write(
        "PlantGuard combines image classification, optional lesion "
        "segmentation, Grad-CAM, plant records, recovery tracking "
        "and farmer-support tools."
    )

    st.warning(
        "AI predictions are preliminary and limited to supported "
        "model classes. Affected-area values are displayed only "
        "when the segmentation model returns a usable measurement."
    )

    st.write(
        "Photo angle, lighting, leaf position and field conditions "
        "affect results. Confirm diagnosis and treatment decisions "
        "with an agricultural expert."
    )