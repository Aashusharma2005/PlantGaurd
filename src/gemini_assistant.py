"""
Gemini-powered Farmer Assistant for PlantGuard AI.

Required .env entries:
    GEMINI_API_KEY=your_api_key
    GEMINI_MODEL=gemini-3.1-flash-lite

Keep .env private and do not upload it to GitHub.
"""

import os
import streamlit as st
from dotenv import load_dotenv
from google import genai


# Load environment variables from the project root.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")


def get_gemini_client():
    """Create a Gemini client without exposing the API key."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add it to the project's .env file."
        )
    return genai.Client(api_key=api_key)


def _analysis_context(analysis):
    """Extract only safe, relevant fields from the PlantGuard scan result."""
    if not isinstance(analysis, dict):
        return "No recent PlantGuard scan is available."

    plant = analysis.get("plant_name") or "Not identified"
    disease = analysis.get("disease_name") or analysis.get("label") or "Not identified"
    confidence = analysis.get("confidence")
    if isinstance(confidence, (int, float)):
        confidence_text = f"{float(confidence) * 100:.1f}%"
    else:
        confidence_text = "Unavailable"

    severity = analysis.get("severity_level")
    affected_area = analysis.get("affected_area", analysis.get("severity"))
    if isinstance(affected_area, (int, float)):
        area_text = f"{float(affected_area):.1f}% (experimental segmentation estimate)"
    else:
        area_text = "Unavailable"

    return (
        f"Plant: {plant}\n"
        f"Predicted disease/class: {disease}\n"
        f"Model confidence: {confidence_text}\n"
        f"Severity label, if present: {severity or 'Unavailable'}\n"
        f"Estimated affected area: {area_text}\n"
        "Important: model confidence is not disease severity, and affected "
        "area is an experimental estimate, not a validated agronomic severity score."
    )


def build_farmer_prompt(question, analysis=None, language="Hindi"):
    """Build a cautious, farmer-friendly prompt with optional scan context."""
    language_instruction = (
        "Reply in simple Hindi. Use familiar words and short sentences."
        if language == "Hindi"
        else "Reply in simple English. Use short, clear sentences."
    )

    return f"""
You are PlantGuard AI's agriculture information assistant for farmers in India.

LANGUAGE:
{language_instruction}

FARMER'S QUESTION:
{question}

LATEST PLANTGUARD SCAN CONTEXT:
{_analysis_context(analysis)}

RULES:
1. Give practical, easy-to-understand agricultural information.
2. Do not claim that an AI prediction is certainly correct.
3. If confidence is low or unavailable, advise the farmer to take a clear
   photo and confirm the diagnosis with a local agriculture officer or KVK.
4. Never invent pesticide names, chemical dosages, mixing ratios, or spray
   schedules. If chemical treatment is asked about, advise checking the
   registered product label and consulting a local agriculture expert.
5. Do not treat segmentation affected-area estimates as verified disease
   severity or proof of recovery.
6. Clearly distinguish general prevention advice from a confirmed diagnosis.
7. If the question is unrelated to farming, politely guide the user back to
   agriculture and plant care.
8. Keep the answer concise, supportive, and useful for a farmer.
9. Do not ask for personal or financial information.
"""


def ask_gemini(question, analysis=None, language="Hindi"):
    """Ask Gemini and return a readable answer or a safe error message."""
    question = str(question or "").strip()
    if not question:
        return (
            "Kripya apna sawaal likhein."
            if language == "Hindi"
            else "Please enter your question."
        )

    try:
        client = get_gemini_client()
        prompt = build_farmer_prompt(question, analysis, language)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        answer = getattr(response, "text", None)
        if answer and str(answer).strip():
            return str(answer).strip()

        return (
            "Abhi jawab nahi mil paaya. Thodi der baad dobara koshish karein."
            if language == "Hindi"
            else "No answer was returned. Please try again in a moment."
        )

    except Exception as exc:
        # Keep technical details in the terminal, not in the farmer-facing UI.
        print(f"PlantGuard Gemini Assistant error: {exc}")
        return (
            "AI assistant abhi busy hai ya connect nahi ho pa raha. "
            "Thodi der baad dobara koshish karein. Zaroori treatment ke liye "
            "local krishi adhikari/KVK se salah lein."
            if language == "Hindi"
            else "The AI assistant is temporarily unavailable. Please try "
                 "again shortly. For treatment decisions, consult your local "
                 "agriculture officer or KVK."
        )


def render_farmer_assistant(analysis=None):
    """
    Render a visible farmer-help card.
    The function is safe to call on the dashboard even when no scan exists.
    """
    # Transparent styling to match PlantGuard's dark-green dashboard.
    st.markdown(
        """
        <style>
        /* Give the chat composer a deliberate solid forest-green surface
           that fits PlantGuard instead of a transparent/white default. */
        [data-testid="stChatMessage"] > div,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
        .st-key-pg_gemini_language,
        .st-key-pg_gemini_language > div,
        .st-key-pg_gemini_language fieldset,
        .st-key-pg_gemini_language label,
        .st-key-pg_gemini_quick_0,
        .st-key-pg_gemini_quick_1,
        .st-key-pg_gemini_quick_2,
        .st-key-pg_gemini_quick_3,
        .st-key-pg_gemini_clear_chat {
            background: transparent !important;
            background-color: transparent !important;
            box-shadow: none !important;
        }
        /* Solid, polished composer dock (not transparent). */
        [data-testid="stBottom"],
        [data-testid="stBottom"] > div,
        [data-testid="stBottomBlockContainer"],
        [data-testid="stBottomBlockContainer"] > div {
            background: #102b1c !important;
            background-color: #102b1c !important;
            background-image: none !important;
            box-shadow: 0 -8px 28px rgba(0,0,0,.22) !important;
            border-top: 1px solid rgba(111,169,125,.38) !important;
        }
        [data-testid="stBottom"] form,
        [data-testid="stBottomBlockContainer"] form {
            background: #102b1c !important;
            border-radius: 18px !important;
            padding: 10px 14px !important;
        }
        [data-testid="stChatMessage"] {
            border: 1px solid rgba(101,169,121,.30) !important;
            border-radius: 14px !important;
            padding: 10px 14px !important;
            margin: 7px 0 !important;
        }
        /* Quick-question and clear-chat buttons: translucent green, never white. */
        .st-key-pg_gemini_quick_0 button,
        .st-key-pg_gemini_quick_1 button,
        .st-key-pg_gemini_quick_2 button,
        .st-key-pg_gemini_quick_3 button,
        .st-key-pg_gemini_clear_chat button {
            background: rgba(25,91,53,.22) !important;
            background-color: rgba(25,91,53,.22) !important;
            color: #effff2 !important;
            border: 1px solid rgba(101,169,121,.55) !important;
            box-shadow: none !important;
        }
        .st-key-pg_gemini_quick_0 button:hover,
        .st-key-pg_gemini_quick_1 button:hover,
        .st-key-pg_gemini_quick_2 button:hover,
        .st-key-pg_gemini_quick_3 button:hover,
        .st-key-pg_gemini_clear_chat button:hover {
            background: rgba(48,125,75,.38) !important;
            border-color: rgba(139,205,154,.8) !important;
        }
        /* Force the entire chat composer (outer shell + BaseWeb wrappers)
           to use the same solid green surface. Streamlit versions differ
           in which nested element receives the default white background. */
        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] > div > div,
        [data-testid="stChatInput"] form,
        [data-testid="stChatInput"] [data-baseweb="textarea"],
        [data-testid="stChatInput"] [data-baseweb="base-input"],
        [data-testid="stChatInput"] [data-baseweb="base-input"] > div {
            background: #183d29 !important;
            background-color: #183d29 !important;
            background-image: none !important;
            border-color: #5b966b !important;
            box-shadow: none !important;
        }
        [data-testid="stChatInput"] textarea,
        [data-testid="stChatInput"] textarea:focus {
            background: #183d29 !important;
            background-color: #183d29 !important;
            color: #f0fff3 !important;
            border: 1px solid #5b966b !important;
            border-radius: 14px !important;
            box-shadow: none !important;
            -webkit-text-fill-color: #f0fff3 !important;
        }
        [data-testid="stChatInput"] button {
            background: #2d7545 !important;
            background-color: #2d7545 !important;
            color: #ffffff !important;
            border: 1px solid #6aa77a !important;
            border-radius: 12px !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #b7d2bd !important;
        }
        .st-key-pg_gemini_language label,
        .st-key-pg_gemini_language p {
            color: #e8f6eb !important;
        }
        </style>
        <div style="
            background: rgba(25,91,53,.30);
            border: 1px solid rgba(101,169,121,.70);
            border-radius: 16px;
            padding: 18px 20px;
            margin: 8px 0 12px 0;
            backdrop-filter: blur(8px);">
            <div style="font-size: 24px; font-weight: 800; color: #f2fff4;">
                🌾 PlantGuard Farmer Assistant
            </div>
            <div style="font-size: 14px; color: #d9efdf; margin-top: 5px;">
                Ask about plant diseases, prevention, crop care and your latest scan.
                / फसल और पौधों से जुड़ा सवाल पूछें।
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    language = st.radio(
        "Assistant language / भाषा",
        ["Hindi", "English"],
        horizontal=True,
        key="pg_gemini_language"
    )

    quick_questions = (
        [
            "Mere paudhe ki pattiyan peeli kyon ho rahi hain?",
            "Is bimari ko failne se kaise rokein?",
            "Paudhe ki rozana dekhbhaal kaise karun?",
            "Mujhe apni latest scan report samjhao."
        ]
        if language == "Hindi"
        else [
            "Why are my plant leaves turning yellow?",
            "How can I prevent this disease from spreading?",
            "How should I care for this plant daily?",
            "Explain my latest scan report."
        ]
    )

    st.caption(
        "Quick questions / Jaldi sawaal"
    )
    quick_cols = st.columns(2)
    selected_question = None

    for index, question in enumerate(quick_questions):
        with quick_cols[index % 2]:
            if st.button(
                question,
                key=f"pg_gemini_quick_{index}",
                use_container_width=True
            ):
                selected_question = question

    if "pg_gemini_chat" not in st.session_state:
        st.session_state["pg_gemini_chat"] = []

    for message in st.session_state["pg_gemini_chat"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    typed_question = st.chat_input(
        "Apna sawaal likhein..." if language == "Hindi"
        else "Type your farming question..."
    )

    question_to_send = selected_question or typed_question

    if question_to_send:
        st.session_state["pg_gemini_chat"].append(
            {"role": "user", "content": question_to_send}
        )

        with st.chat_message("user"):
            st.markdown(question_to_send)

        with st.chat_message("assistant"):
            with st.spinner(
                "Jawab taiyaar ho raha hai..." if language == "Hindi"
                else "Preparing your answer..."
            ):
                answer = ask_gemini(
                    question_to_send,
                    analysis=analysis,
                    language=language
                )
            st.markdown(answer)

        st.session_state["pg_gemini_chat"].append(
            {"role": "assistant", "content": answer}
        )

    if st.session_state["pg_gemini_chat"]:
        if st.button(
            "Chat clear karein" if language == "Hindi" else "Clear chat",
            key="pg_gemini_clear_chat"
        ):
            st.session_state["pg_gemini_chat"] = []
            st.rerun()

    st.caption(
        "AI ki salah sirf jaankari ke liye hai. Rog aur treatment ki pushti "
        "local krishi visheshagya/KVK se karein."
        if language == "Hindi"
        else "AI guidance is informational. Confirm diagnosis and treatment "
             "with a local agricultural expert or KVK."
    )
