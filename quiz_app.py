import os
import json
import html
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# =====================================================
# SVG ICON HELPERS (Emoji replacements)
# =====================================================

def svg_icon(name: str, size: int = 20, color: str = "currentColor") -> str:
    icons = {
        "sparkles": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M12 3l1.9 4.6L18.5 9.5l-4.6 1.9L12 16l-1.9-4.6L5.5 9.5l4.6-1.9L12 3z"/>'
            f'<path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9L19 15z"/>'
            f'</svg>'
        ),
        "book": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
            f'<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>'
            f'</svg>'
        ),
        "target": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="12" cy="12" r="10"/>'
            f'<circle cx="12" cy="12" r="6"/>'
            f'<circle cx="12" cy="12" r="2"/>'
            f'</svg>'
        ),
        "clipboard": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect x="8" y="2" width="8" height="4" rx="1"/>'
            f'<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
            f'<path d="M9 12h6"/><path d="M9 16h6"/>'
            f'</svg>'
        ),
        "chart": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M3 3v18h18"/>'
            f'<path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>'
            f'</svg>'
        ),
        "bulb": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M9 18h6"/><path d="M10 22h4"/>'
            f'<path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/>'
            f'</svg>'
        ),
        "check": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M20 6L9 17l-5-5"/>'
            f'</svg>'
        ),
        "award": (
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="12" cy="8" r="6"/>'
            f'<path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>'
            f'</svg>'
        ),
    }
    return icons.get(name, "")

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Quizero AI | Smart Quiz Platform",
    page_icon="Q",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# SESSION STATE
# =====================================================

DEFAULTS = {
    "theme": "Dark",
    "quiz_data": None,
    "submitted": False,
    "user_answers": {},
    "quiz_topic": "",
    "quiz_difficulty": "Easy",
    "quiz_count": 10,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =====================================================
# THEME CONFIGURATION (Pastel Dreamland Adventure)
# =====================================================

THEMES = {
    "Dark": {  # Dreamland Night (pastel on deep plum)
        "bg": "#1E1B2E",
        "sidebar": "#262238",
        "card": "#2D2845",
        "card2": "#383259",
        "option_bg": "#332E50",
        "option_hover": "#443D6B",
        "text": "#FDF4FF",
        "muted": "#BFB2DD",
        "border": "#4D4575",
        "accent": "#C4B5FD",
        "accent2": "#F9A8D4",
        "input": "#25213A",
        "success": "#86EFAC",
        "success_bg": "rgba(134, 239, 172, 0.14)",
        "danger": "#FDA4AF",
        "danger_bg": "rgba(253, 164, 175, 0.14)",
        "glow1": "rgba(196, 181, 253, 0.16)",
        "glow2": "rgba(249, 168, 212, 0.12)",
        "btn_text": "#2D2245",
        "pop": "#8B73D6",
        "shadow_3d": "0 20px 40px -15px rgba(0, 0, 0, 0.6), 0 0 0 1px rgba(196, 181, 253, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.08)",
        "btn_3d": "0 6px 0 #8B73D6, 0 14px 24px rgba(249, 168, 212, 0.25)",
    },
    "Light": {  # Dreamland Adventure (soft pastel)
        "bg": "#FDF6FF",
        "sidebar": "#FFFFFF",
        "card": "#FFFFFF",
        "card2": "#F3EBFF",
        "option_bg": "#FAF5FF",
        "option_hover": "#EADCFF",
        "text": "#3B2F5C",
        "muted": "#8A7BA8",
        "border": "#E2D4F5",
        "accent": "#B197FC",
        "accent2": "#74C0FC",
        "input": "#FFFFFF",
        "success": "#2FAF7F",
        "success_bg": "rgba(134, 239, 172, 0.25)",
        "danger": "#E5577F",
        "danger_bg": "rgba(253, 164, 175, 0.28)",
        "glow1": "rgba(177, 151, 252, 0.20)",
        "glow2": "rgba(255, 183, 213, 0.25)",
        "btn_text": "#FFFFFF",
        "pop": "#9378E0",
        "shadow_3d": "0 18px 35px -12px rgba(147, 120, 224, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.9)",
        "btn_3d": "0 6px 0 #9378E0, 0 12px 20px rgba(116, 192, 252, 0.3)",
    }
}

C = THEMES[st.session_state.theme]

# =====================================================
# 3D CUSTOM CSS
# =====================================================

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    .stApp {{
        background:
            radial-gradient(circle at 15% 10%, {C["glow1"]}, transparent 35%),
            radial-gradient(circle at 85% 15%, {C["glow2"]}, transparent 35%),
            {C["bg"]};
        color: {C["text"]};
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stSidebar"] {{
        background: {C["sidebar"]};
        border-right: 1px solid {C["border"]};
    }}

    [data-testid="stSidebar"] * {{
        color: {C["text"]};
    }}

    h1, h2, h3, h4, p, label, span {{
        color: {C["text"]};
    }}

    .block-container {{
        max-width: 1000px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        perspective: 1200px;
    }}

    /* 3D BRANDING */
    .brand-wrapper {{
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 6px 0 14px 0;
    }}

    .brand-mark {{
        width: 46px;
        height: 46px;
        min-width: 46px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, {C["accent"]}, {C["accent2"]});
        color: {C["btn_text"]} !important;
        font-size: 24px;
        font-weight: 800;
        box-shadow: 0 5px 0 {C["pop"]}, 0 10px 20px {C["glow1"]};
        transform: translateY(-2px);
    }}

    .brand-name {{
        font-size: 21px;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: {C["text"]};
    }}

    .brand-tagline {{
        font-size: 10px;
        letter-spacing: 1.2px;
        font-weight: 700;
        color: {C["muted"]};
        margin-top: 3px;
    }}

    .side-label {{
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.2px;
        color: {C["muted"]};
        text-transform: uppercase;
        margin-bottom: 8px;
    }}

    .side-item {{
        display: flex;
        align-items: center;
        gap: 9px;
        font-size: 13.5px;
        padding: 6px 0;
    }}

    /* 3D HERO STAGE */
    .hero-3d {{
        background: linear-gradient(145deg, {C["card2"]}, {C["card"]});
        border: 1px solid {C["border"]};
        border-radius: 24px;
        padding: 40px 26px;
        text-align: center;
        margin-bottom: 28px;
        box-shadow: {C["shadow_3d"]};
        transform-style: preserve-3d;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease;
    }}

    .hero-3d:hover {{
        transform: rotateX(3deg) rotateY(-3deg) translateY(-4px);
    }}

    .hero-badge {{
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 7px 16px;
        border-radius: 999px;
        background: {C["bg"]};
        border: 1px solid {C["border"]};
        color: {C["accent2"]};
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.3px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    }}

    .hero-title {{
        font-size: clamp(30px, 4.8vw, 46px);
        font-weight: 800;
        letter-spacing: -1.4px;
        line-height: 1.15;
        margin-top: 16px;
        background: linear-gradient(90deg, {C["accent"]}, {C["accent2"]});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        filter: drop-shadow(0 8px 16px {C["glow1"]});
    }}

    .hero-description {{
        color: {C["muted"]};
        font-size: 15px;
        line-height: 1.65;
        max-width: 580px;
        margin: 12px auto 0 auto;
    }}

    /* SECTION HEADINGS */
    .section-heading {{
        font-size: 22px;
        font-weight: 800;
        letter-spacing: -0.4px;
        margin-bottom: 4px;
    }}

    .section-description {{
        font-size: 14px;
        color: {C["muted"]};
        margin-bottom: 18px;
    }}

    /* 3D FEATURE CARDS */
    .feature-card-3d {{
        background: linear-gradient(160deg, {C["card2"]}, {C["card"]});
        border: 1px solid {C["border"]};
        border-radius: 18px;
        padding: 22px;
        height: 100%;
        box-shadow: {C["shadow_3d"]};
        transform-style: preserve-3d;
        transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease;
    }}

    .feature-card-3d:hover {{
        transform: perspective(900px) rotateX(6deg) rotateY(-5deg) translateY(-6px);
        border-color: {C["accent2"]};
    }}

    .feature-icon-3d {{
        width: 44px;
        height: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: {C["accent2"]};
        background: {C["bg"]};
        border: 1px solid {C["border"]};
        margin-bottom: 12px;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.25);
    }}

    .feature-title {{
        font-size: 15.5px;
        font-weight: 700;
    }}

    .feature-description {{
        color: {C["muted"]};
        font-size: 13px;
        line-height: 1.55;
        margin-top: 6px;
    }}

    /* META BAR */
    .meta-bar {{
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 22px;
    }}

    .meta-pill {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        padding: 7px 15px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.18);
    }}

    .meta-pill span {{
        color: {C["accent2"]};
        font-weight: 700;
    }}

    /* 3D QUESTION BLOCKS */
    .question-header-3d {{
        background: linear-gradient(145deg, {C["card2"]}, {C["card"]});
        border: 1px solid {C["border"]};
        border-bottom: none;
        border-radius: 18px 18px 0 0;
        padding: 20px 22px 14px 22px;
        margin-top: 20px;
        box-shadow: {C["shadow_3d"]};
    }}

    .question-number {{
        color: {C["accent2"]};
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }}

    .question-text {{
        font-size: 16.5px;
        font-weight: 700;
        line-height: 1.55;
        margin-top: 8px;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-top: none;
        border-radius: 0 0 18px 18px;
        padding: 8px 22px 22px 22px;
        gap: 10px;
        box-shadow: {C["shadow_3d"]};
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] > label {{
        background: {C["option_bg"]};
        border: 1px solid {C["border"]};
        border-radius: 12px;
        padding: 12px 16px !important;
        margin: 0 !important;
        width: 100%;
        cursor: pointer;
        box-shadow: 0 3px 0 rgba(0, 0, 0, 0.25);
        transition: all 0.16s ease;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {{
        background: {C["option_hover"]};
        border-color: {C["accent2"]};
        transform: translateX(4px);
    }}

    [data-testid="stSidebar"] div[data-testid="stRadio"] > div[role="radiogroup"] {{
        background: transparent;
        border: none;
        padding: 0;
        box-shadow: none;
        gap: 8px;
    }}

    [data-testid="stSidebar"] div[data-testid="stRadio"] > div[role="radiogroup"] > label {{
        padding: 6px 12px !important;
        width: auto;
        border-radius: 8px;
        box-shadow: none;
    }}

    /* 3D RESULTS */
    .result-hero-3d {{
        background: linear-gradient(145deg, {C["card2"]}, {C["card"]});
        border: 1px solid {C["border"]};
        border-radius: 22px;
        padding: 36px 20px;
        text-align: center;
        margin: 16px 0 24px 0;
        box-shadow: {C["shadow_3d"]};
    }}

    .result-score {{
        font-size: 62px;
        font-weight: 800;
        line-height: 1;
        background: linear-gradient(90deg, {C["accent"]}, {C["accent2"]});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .result-subtitle {{
        color: {C["muted"]};
        font-size: 15px;
        margin-top: 8px;
    }}

    .review-card-3d {{
        background: linear-gradient(155deg, {C["card2"]}, {C["card"]});
        border: 1px solid {C["border"]};
        border-radius: 18px;
        padding: 22px;
        margin: 16px 0;
        box-shadow: {C["shadow_3d"]};
    }}

    .correct-box {{
        background: {C["success_bg"]};
        border: 1px solid {C["success"]};
        color: {C["success"]} !important;
        border-radius: 10px;
        padding: 12px 15px;
        margin-top: 12px;
        font-size: 14px;
        font-weight: 600;
    }}

    .wrong-box {{
        background: {C["danger_bg"]};
        border: 1px solid {C["danger"]};
        color: {C["danger"]} !important;
        border-radius: 10px;
        padding: 12px 15px;
        margin-top: 12px;
        font-size: 14px;
        font-weight: 600;
    }}

    .explanation {{
        background: {C["bg"]};
        border: 1px solid {C["border"]};
        border-radius: 12px;
        padding: 14px 16px;
        font-size: 13.5px;
        line-height: 1.65;
        margin-top: 14px;
    }}

    /* CONTAINERS & INPUTS */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]} !important;
        border-radius: 20px !important;
        padding: 10px;
        box-shadow: {C["shadow_3d"]};
    }}

    .stTextArea textarea,
    .stTextInput input {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        border-radius: 12px !important;
    }}

    .stSelectbox div[data-baseweb="select"] > div {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border-color: {C["border"]} !important;
        border-radius: 12px !important;
    }}

    /* 3D TACTILE BUTTONS */
    .stButton > button,
    .stFormSubmitButton > button {{
        background: linear-gradient(100deg, {C["accent"]}, {C["accent2"]});
        color: {C["btn_text"]} !important;
        border: none !important;
        border-radius: 14px !important;
        min-height: 50px;
        font-size: 15px !important;
        font-weight: 800 !important;
        box-shadow: {C["btn_3d"]};
        transition: all 0.14s ease;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        transform: translateY(-2px);
    }}

    .stButton > button:active,
    .stFormSubmitButton > button:active {{
        transform: translateY(4px);
        box-shadow: 0 2px 0 {C["pop"]};
    }}

    button[kind="secondary"] {{
        background: {C["card"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        box-shadow: 0 4px 0 rgba(0, 0, 0, 0.25) !important;
        min-height: 42px !important;
        font-size: 13.5px !important;
    }}

    [data-testid="stMetric"] {{
        background: linear-gradient(145deg, {C["card2"]}, {C["card"]});
        border: 1px solid {C["border"]};
        border-radius: 16px;
        padding: 16px 20px;
        box-shadow: {C["shadow_3d"]};
    }}

    .footer {{
        text-align: center;
        color: {C["muted"]};
        padding: 36px 0 10px;
        font-size: 12.5px;
        border-top: 1px solid {C["border"]};
        margin-top: 40px;
    }}

    .footer-brand {{
        color: {C["accent2"]};
        font-size: 15px;
        font-weight: 800;
    }}

    @media (max-width: 640px) {{
        .hero-3d:hover, .feature-card-3d:hover {{
            transform: none;
        }}
        .result-score {{
            font-size: 48px;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def reset_quiz():
    st.session_state.quiz_data = None
    st.session_state.submitted = False
    st.session_state.user_answers = {}
    st.session_state.quiz_topic = ""
    for i in range(50):
        key = f"answer_{i}"
        if key in st.session_state:
            del st.session_state[key]

def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return key.strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown(
        '<div class="brand-wrapper">'
        '<div class="brand-mark">Q</div>'
        '<div>'
        '<div class="brand-name">Quizero AI</div>'
        '<div class="brand-tagline">LEARN SMARTER. TEST BETTER.</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown('<div class="side-label">Appearance</div>', unsafe_allow_html=True)
    st.radio(
        "Select theme",
        ["Dark", "Light"],
        key="theme",
        horizontal=True,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown('<div class="side-label">Features</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="side-item">{svg_icon("book", 15, C["accent2"])} Create quizzes on any topic</div>'
        f'<div class="side-item">{svg_icon("target", 15, C["accent2"])} Custom difficulty levels</div>'
        f'<div class="side-item">{svg_icon("clipboard", 15, C["accent2"])} Practice up to 50 MCQs</div>'
        f'<div class="side-item">{svg_icon("chart", 15, C["accent2"])} Instant score analytics</div>'
        f'<div class="side-item">{svg_icon("bulb", 15, C["accent2"])} Detailed explanations</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown('<div class="side-label">About</div>', unsafe_allow_html=True)
    st.caption(
        "A smarter way to practice, test your knowledge, and accelerate your learning."
    )

# =====================================================
# QUIZ GENERATION FUNCTION
# =====================================================

def generate_quiz(topic, count, difficulty):
    api_key = get_api_key()

    if not api_key:
        st.error("Quizero AI is not configured. Please add your GROQ_API_KEY.")
        return None

    client = Groq(api_key=api_key)
    all_questions = []
    batch_size = 10
    total_batches = (count + batch_size - 1) // batch_size

    progress = st.progress(0)
    status = st.empty()

    try:
        for batch_number in range(total_batches):
            start = batch_number * batch_size
            current_count = min(batch_size, count - start)

            status.info(f"Generating batch {batch_number + 1} of {total_batches}...")

            prompt = f"""
You are an expert educational quiz generator.
Create exactly {current_count} NEW multiple-choice questions.

Topic: {topic}
Difficulty: {difficulty}

Requirements:
1. Generate exactly {current_count} questions.
2. Each question must have exactly four distinct options.
3. Each question must have only one correct answer.
4. The correct_answer must match one of the options character-for-character.
5. Provide a clear, concise explanation.
6. Avoid repeating concepts from earlier questions.
7. Return valid JSON only without markdown fences.

Required JSON structure:
{{
    "questions": [
        {{
            "question": "Question text",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_answer": "Exact correct option",
            "explanation": "Explanation of the answer"
        }}
    ]
}}
"""

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional educational quiz generator. Return valid JSON only."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=4500,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content
            if not content:
                raise ValueError("AI returned an empty response.")

            quiz = json.loads(content)
            questions = quiz.get("questions", [])

            if not isinstance(questions, list) or len(questions) != current_count:
                raise ValueError("AI returned an incorrect number of questions.")

            for q in questions:
                required_fields = ["question", "options", "correct_answer", "explanation"]
                if not isinstance(q, dict) or not all(f in q for f in required_fields):
                    raise ValueError("A question is missing required fields.")
                if not isinstance(q["question"], str) or not q["question"].strip():
                    raise ValueError("Question text is empty.")
                if not isinstance(q["options"], list) or len(q["options"]) != 4:
                    raise ValueError("Each question must have four options.")
                if len(set(q["options"])) != 4:
                    raise ValueError("Duplicate options detected.")
                if q["correct_answer"] not in q["options"]:
                    raise ValueError("Correct answer does not match options.")
                if not isinstance(q["explanation"], str) or not q["explanation"].strip():
                    raise ValueError("Explanation is missing.")

            all_questions.extend(questions)
            progress.progress((batch_number + 1) / total_batches)

        progress.empty()
        status.empty()

        normalized = [q["question"].strip().lower() for q in all_questions]
        if len(set(normalized)) != len(normalized):
            raise ValueError("Duplicate questions were generated. Please try again.")

        return {"questions": all_questions}

    except json.JSONDecodeError:
        progress.empty()
        status.empty()
        st.error("AI returned an invalid JSON response. Please try again.")
    except Exception as e:
        progress.empty()
        status.empty()
        st.error(f"Unable to generate quiz: {e}")

    return None

# =====================================================
# HOME SCREEN
# =====================================================

if st.session_state.quiz_data is None:

    st.markdown(
        f'<div class="hero-3d">'
        f'<div class="hero-badge">{svg_icon("sparkles", 14, C["accent2"])} AI-POWERED LEARNING PLATFORM</div>'
        f'<div class="hero-title">Make Knowledge Your Strength.</div>'
        f'<div class="hero-description">'
        f'Generate tailored multiple-choice quizzes on any subject in seconds, test your understanding, and master concepts with instant feedback.'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)
    features = [
        ("book", "Any Topic", "Enter any subject, syllabus chapter, or programming concept."),
        ("target", "Custom Difficulty", "Scale questions from beginner-friendly to exam-level."),
        ("chart", "Instant Insights", "Get immediate grading with step-by-step explanations.")
    ]

    for column, feature in zip([col1, col2, col3], features):
        with column:
            st.markdown(
                f'<div class="feature-card-3d">'
                f'<div class="feature-icon-3d">{svg_icon(feature[0], 22, C["accent2"])}</div>'
                f'<div class="feature-title">{feature[1]}</div>'
                f'<div class="feature-description">{feature[2]}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.write("")
    st.write("")

    with st.container(border=True):
        st.markdown('<div class="section-heading">Configure Your Quiz</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-description">Enter a topic and select your preferred settings below.</div>',
            unsafe_allow_html=True
        )

        topic = st.text_area(
            "Topic or Study Material",
            placeholder="e.g., Python OOP Concepts, Database Normalization, Operating Systems, World History...",
            height=110,
            key="topic_input"
        )

        col1, col2 = st.columns(2)
        with col1:
            count = st.slider(
                "Number of Questions",
                min_value=3,
                max_value=50,
                value=10,
                step=1,
                key="question_count"
            )
        with col2:
            difficulty = st.selectbox(
                "Difficulty Level",
                ["Easy", "Medium", "Hard"],
                key="difficulty_select"
            )

        st.write("")
        generate_clicked = st.button("Generate Quiz", use_container_width=True)

    if generate_clicked:
        if not topic.strip():
            st.warning("Please enter a topic before generating your quiz.")
        else:
            with st.spinner("Crafting your personalized quiz..."):
                quiz = generate_quiz(topic.strip(), count, difficulty)

            if quiz:
                st.session_state.quiz_data = quiz
                st.session_state.quiz_topic = topic.strip()
                st.session_state.quiz_difficulty = difficulty
                st.session_state.quiz_count = count
                st.session_state.submitted = False
                st.session_state.user_answers = {}
                for i in range(50):
                    key = f"answer_{i}"
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()

# =====================================================
# QUIZ SCREEN (ATTEMPTING)
# =====================================================

elif not st.session_state.submitted:

    questions = st.session_state.quiz_data["questions"]

    top_col1, top_col2 = st.columns([4, 1])
    with top_col1:
        st.markdown('<div class="section-heading">Active Quiz</div>', unsafe_allow_html=True)
    with top_col2:
        if st.button("Change Topic", type="secondary", use_container_width=True):
            reset_quiz()
            st.rerun()

    st.markdown(
        f'<div class="meta-bar">'
        f'<div class="meta-pill">Topic: <span>{html.escape(st.session_state.quiz_topic, quote=False)}</span></div>'
        f'<div class="meta-pill">Difficulty: <span>{html.escape(st.session_state.quiz_difficulty, quote=False)}</span></div>'
        f'<div class="meta-pill">Questions: <span>{len(questions)}</span></div>'
        f'</div>',
        unsafe_allow_html=True
    )

    with st.form("quiz_form"):
        selected_answers = {}

        for index, q in enumerate(questions):
            st.markdown(
                f'<div class="question-header-3d">'
                f'<div class="question-number">Question {index + 1} of {len(questions)}</div>'
                f'<div class="question-text">{html.escape(q["question"], quote=False)}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

            selected_answers[index] = st.radio(
                f"Options for Question {index + 1}",
                q["options"],
                index=None,
                key=f"answer_{index}",
                label_visibility="collapsed"
            )

        st.write("")
        submitted = st.form_submit_button("Submit My Answers", use_container_width=True)

    if submitted:
        unanswered = [i + 1 for i, ans in selected_answers.items() if ans is None]
        if unanswered:
            st.warning(
                f"Please answer all questions before submitting. Unanswered: {', '.join(map(str, unanswered))}"
            )
        else:
            st.session_state.user_answers = selected_answers
            st.session_state.submitted = True
            st.rerun()

# =====================================================
# RESULTS SCREEN
# =====================================================

else:

    questions = st.session_state.quiz_data["questions"]
    correct = sum(
        1 for index, q in enumerate(questions)
        if st.session_state.user_answers[index] == q["correct_answer"]
    )
    total = len(questions)
    wrong = total - correct
    percentage = (correct / total) * 100

    st.markdown('<div class="section-heading">Quiz Summary</div>', unsafe_allow_html=True)

    st.markdown(
        f'<div class="result-hero-3d">'
        f'<div class="result-score">{percentage:.0f}%</div>'
        f'<h2 style="margin-top: 10px; margin-bottom: 4px;">Quiz Completed!</h2>'
        f'<div class="result-subtitle">'
        f'You answered <b>{correct}</b> out of <b>{total}</b> questions correctly.'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Questions", total)
    col2.metric("Correct Answers", correct)
    col3.metric("Incorrect Answers", wrong)

    st.write("")
    st.progress(percentage / 100)

    if percentage == 100:
        st.success("Outstanding! Perfect score.")
    elif percentage >= 80:
        st.success("Excellent work! Strong command over the topic.")
    elif percentage >= 60:
        st.info("Good job! Review the explanations below to master the rest.")
    else:
        st.warning("Keep practicing! Review the explanations below to strengthen your concepts.")

    st.divider()

    st.markdown('<div class="section-heading">Detailed Answer Review</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">Review your selections and read explanations for each question.</div>',
        unsafe_allow_html=True
    )

    for index, q in enumerate(questions):
        user_answer = st.session_state.user_answers[index]
        correct_answer = q["correct_answer"]
        is_correct = user_answer == correct_answer

        safe_question = html.escape(q["question"], quote=False)
        safe_user = html.escape(user_answer, quote=False)
        safe_correct = html.escape(correct_answer, quote=False)
        safe_explanation = html.escape(q["explanation"], quote=False)

        if is_correct:
            answer_html = f'<div class="correct-box">Your Answer: {safe_user}</div>'
        else:
            answer_html = (
                f'<div class="wrong-box">Your Answer: {safe_user}</div>'
                f'<div class="correct-box">Correct Answer: {safe_correct}</div>'
            )

        review_html = (
            f'<div class="review-card-3d">'
            f'<div class="question-number">Question {index + 1}</div>'
            f'<div class="question-text">{safe_question}</div>'
            f'{answer_html}'
            f'<div class="explanation"><b>Explanation:</b> {safe_explanation}</div>'
            f'</div>'
        )

        st.markdown(review_html, unsafe_allow_html=True)

    st.write("")
    if st.button("Start a New Quiz", use_container_width=True):
        reset_quiz()
        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.markdown(
    '<div class="footer">'
    '<div class="footer-brand">QUIZERO AI</div>'
    'Learn Smarter. Test Better. &nbsp;|&nbsp; &copy; 2026 Quizero AI'
    '</div>',
    unsafe_allow_html=True
)
