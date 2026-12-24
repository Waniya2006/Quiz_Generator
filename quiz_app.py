import os
import json
import html
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Quizero AI | Assessment Platform",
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
# THEME CONFIGURATION (Executive Dark & Crisp Light)
# =====================================================

THEMES = {
    "Dark": {
        "bg": "#0F1117",
        "sidebar": "#161922",
        "card": "#1A1D27",
        "card2": "#212533",
        "option_bg": "#1F2330",
        "option_hover": "#282D3E",
        "text": "#F3F4F6",
        "muted": "#9CA3AF",
        "border": "#2E3345",
        "accent": "#6366F1",
        "accent2": "#818CF8",
        "input": "#141720",
        "success": "#10B981",
        "success_bg": "rgba(16, 185, 129, 0.12)",
        "danger": "#EF4444",
        "danger_bg": "rgba(239, 68, 68, 0.12)",
        "glow1": "rgba(99, 102, 241, 0.10)",
        "glow2": "rgba(129, 140, 248, 0.08)",
        "btn_text": "#FFFFFF",
        "shadow": "0 10px 28px -8px rgba(0, 0, 0, 0.45), 0 0 0 1px rgba(255, 255, 255, 0.04)",
    },
    "Light": {
        "bg": "#F8FAFC",
        "sidebar": "#FFFFFF",
        "card": "#FFFFFF",
        "card2": "#F1F5F9",
        "option_bg": "#F8FAFC",
        "option_hover": "#EEF2FF",
        "text": "#0F172A",
        "muted": "#64748B",
        "border": "#E2E8F0",
        "accent": "#4F46E5",
        "accent2": "#6366F1",
        "input": "#FFFFFF",
        "success": "#059669",
        "success_bg": "rgba(16, 185, 129, 0.10)",
        "danger": "#DC2626",
        "danger_bg": "rgba(239, 68, 68, 0.10)",
        "glow1": "rgba(79, 70, 229, 0.07)",
        "glow2": "rgba(99, 102, 241, 0.05)",
        "btn_text": "#FFFFFF",
        "shadow": "0 8px 24px -10px rgba(15, 23, 42, 0.08), 0 0 0 1px rgba(15, 23, 42, 0.03)",
    }
}

C = THEMES[st.session_state.theme]

# =====================================================
# PROFESSIONAL CUSTOM CSS
# =====================================================

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .stApp {{
        background:
            radial-gradient(circle at 10% 0%, {C["glow1"]}, transparent 40%),
            radial-gradient(circle at 90% 10%, {C["glow2"]}, transparent 40%),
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
        max-width: 980px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}

    /* BRANDING */
    .brand-wrapper {{
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 4px 0 12px 0;
    }}

    .brand-mark {{
        width: 40px;
        height: 40px;
        min-width: 40px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: {C["accent"]};
        color: #FFFFFF !important;
        font-size: 20px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }}

    .brand-name {{
        font-size: 18px;
        font-weight: 800;
        letter-spacing: -0.4px;
        color: {C["text"]};
    }}

    .brand-tagline {{
        font-size: 10px;
        letter-spacing: 1px;
        font-weight: 600;
        color: {C["muted"]};
        margin-top: 2px;
        text-transform: uppercase;
    }}

    .side-label {{
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 1.2px;
        color: {C["muted"]};
        text-transform: uppercase;
        margin-bottom: 10px;
    }}

    .side-item {{
        font-size: 13px;
        padding: 5px 0;
        color: {C["muted"]};
        display: flex;
        align-items: center;
        gap: 8px;
    }}

    .side-dot {{
        width: 5px;
        height: 5px;
        border-radius: 50%;
        background: {C["accent"]};
        display: inline-block;
    }}

    /* HERO */
    .hero-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 16px;
        padding: 44px 32px;
        text-align: center;
        margin-bottom: 24px;
        box-shadow: {C["shadow"]};
    }}

    .hero-badge {{
        display: inline-block;
        padding: 5px 14px;
        border-radius: 999px;
        background: {C["card2"]};
        border: 1px solid {C["border"]};
        color: {C["accent2"]};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.1px;
        text-transform: uppercase;
    }}

    .hero-title {{
        font-size: clamp(28px, 4.5vw, 42px);
        font-weight: 800;
        letter-spacing: -1.2px;
        line-height: 1.15;
        margin-top: 18px;
        color: {C["text"]};
    }}

    .hero-description {{
        color: {C["muted"]};
        font-size: 15px;
        line-height: 1.65;
        max-width: 560px;
        margin: 14px auto 0 auto;
    }}

    /* SECTION HEADINGS */
    .section-heading {{
        font-size: 20px;
        font-weight: 700;
        letter-spacing: -0.3px;
        margin-bottom: 4px;
    }}

    .section-description {{
        font-size: 13.5px;
        color: {C["muted"]};
        margin-bottom: 18px;
    }}

    /* FEATURE CARDS */
    .feature-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 14px;
        padding: 20px;
        height: 100%;
        box-shadow: {C["shadow"]};
        transition: border-color 0.2s ease;
    }}

    .feature-card:hover {{
        border-color: {C["accent"]};
    }}

    .feature-index {{
        display: inline-block;
        font-size: 11px;
        font-weight: 700;
        color: {C["accent2"]};
        background: {C["card2"]};
        border: 1px solid {C["border"]};
        border-radius: 6px;
        padding: 3px 8px;
        margin-bottom: 12px;
        letter-spacing: 0.6px;
    }}

    .feature-title {{
        font-size: 15px;
        font-weight: 700;
        color: {C["text"]};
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
        margin-bottom: 20px;
    }}

    .meta-pill {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 12.5px;
        font-weight: 500;
        color: {C["muted"]};
    }}

    .meta-pill span {{
        color: {C["text"]};
        font-weight: 600;
        margin-left: 4px;
    }}

    /* QUESTION BLOCKS */
    .question-header {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-bottom: none;
        border-radius: 14px 14px 0 0;
        padding: 20px 22px 12px 22px;
        margin-top: 18px;
    }}

    .question-number {{
        color: {C["accent2"]};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
    }}

    .question-text {{
        font-size: 16px;
        font-weight: 600;
        line-height: 1.55;
        margin-top: 8px;
        color: {C["text"]};
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-top: none;
        border-radius: 0 0 14px 14px;
        padding: 6px 22px 20px 22px;
        gap: 8px;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] > label {{
        background: {C["option_bg"]};
        border: 1px solid {C["border"]};
        border-radius: 10px;
        padding: 11px 15px !important;
        margin: 0 !important;
        width: 100%;
        cursor: pointer;
        transition: all 0.15s ease;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {{
        background: {C["option_hover"]};
        border-color: {C["accent"]};
    }}

    [data-testid="stSidebar"] div[data-testid="stRadio"] > div[role="radiogroup"] {{
        background: transparent;
        border: none;
        padding: 0;
        gap: 8px;
    }}

    [data-testid="stSidebar"] div[data-testid="stRadio"] > div[role="radiogroup"] > label {{
        padding: 6px 12px !important;
        width: auto;
        border-radius: 8px;
    }}

    /* RESULTS */
    .result-hero {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 16px;
        padding: 36px 20px;
        text-align: center;
        margin: 14px 0 22px 0;
        box-shadow: {C["shadow"]};
    }}

    .result-score {{
        font-size: 56px;
        font-weight: 800;
        line-height: 1;
        color: {C["accent2"]};
        letter-spacing: -1.5px;
    }}

    .result-subtitle {{
        color: {C["muted"]};
        font-size: 14.5px;
        margin-top: 8px;
    }}

    .review-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 14px;
        padding: 20px 22px;
        margin: 14px 0;
    }}

    .correct-box {{
        background: {C["success_bg"]};
        border: 1px solid {C["success"]};
        color: {C["success"]} !important;
        border-radius: 8px;
        padding: 10px 14px;
        margin-top: 12px;
        font-size: 13.5px;
        font-weight: 600;
    }}

    .wrong-box {{
        background: {C["danger_bg"]};
        border: 1px solid {C["danger"]};
        color: {C["danger"]} !important;
        border-radius: 8px;
        padding: 10px 14px;
        margin-top: 12px;
        font-size: 13.5px;
        font-weight: 600;
    }}

    .explanation {{
        background: {C["input"]};
        border: 1px solid {C["border"]};
        border-radius: 10px;
        padding: 13px 15px;
        font-size: 13.5px;
        line-height: 1.6;
        margin-top: 12px;
        color: {C["muted"]};
    }}

    /* CONTAINERS & INPUTS */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]} !important;
        border-radius: 16px !important;
        padding: 10px;
        box-shadow: {C["shadow"]};
    }}

    .stTextArea textarea,
    .stTextInput input {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        border-radius: 10px !important;
    }}

    .stSelectbox div[data-baseweb="select"] > div {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border-color: {C["border"]} !important;
        border-radius: 10px !important;
    }}

    /* BUTTONS */
    .stButton > button,
    .stFormSubmitButton > button {{
        background: {C["accent"]};
        color: {C["btn_text"]} !important;
        border: none !important;
        border-radius: 10px !important;
        min-height: 46px;
        font-size: 14px !important;
        font-weight: 600 !important;
        transition: background-color 0.15s ease, transform 0.1s ease;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        background: {C["accent2"]};
    }}

    button[kind="secondary"] {{
        background: {C["card"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        min-height: 40px !important;
        font-size: 13px !important;
    }}

    button[kind="secondary"]:hover {{
        border-color: {C["accent"]} !important;
        background: {C["card2"]} !important;
    }}

    [data-testid="stMetric"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 12px;
        padding: 16px 20px;
    }}

    .footer {{
        text-align: center;
        color: {C["muted"]};
        padding: 32px 0 10px;
        font-size: 12px;
        border-top: 1px solid {C["border"]};
        margin-top: 40px;
    }}

    .footer-brand {{
        color: {C["text"]};
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.8px;
        margin-bottom: 4px;
    }}

    @media (max-width: 640px) {{
        .result-score {{
            font-size: 44px;
        }}
        .hero-card {{
            padding: 32px 18px;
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
        '<div class="brand-tagline">Assessment Platform</div>'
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

    st.markdown('<div class="side-label">Capabilities</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="side-item"><span class="side-dot"></span>Topic-based quiz generation</div>'
        '<div class="side-item"><span class="side-dot"></span>Adjustable difficulty tiers</div>'
        '<div class="side-item"><span class="side-dot"></span>Up to 50 multiple-choice items</div>'
        '<div class="side-item"><span class="side-dot"></span>Automated score analytics</div>'
        '<div class="side-item"><span class="side-dot"></span>Structured answer explanations</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown('<div class="side-label">Overview</div>', unsafe_allow_html=True)
    st.caption(
        "A focused assessment environment for structured practice, knowledge validation, and concept review."
    )

# =====================================================
# QUIZ GENERATION FUNCTION
# =====================================================

def generate_quiz(topic, count, difficulty):
    api_key = get_api_key()

    if not api_key:
        st.error("Configuration error: GROQ_API_KEY is missing. Please add it to your environment or Streamlit secrets.")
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
You are an expert educational assessment designer.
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
                raise ValueError("The model returned an empty response.")

            quiz = json.loads(content)
            questions = quiz.get("questions", [])

            if not isinstance(questions, list) or len(questions) != current_count:
                raise ValueError("The model returned an incorrect number of questions.")

            for q in questions:
                required_fields = ["question", "options", "correct_answer", "explanation"]
                if not isinstance(q, dict) or not all(f in q for f in required_fields):
                    raise ValueError("A generated question is missing required fields.")
                if not isinstance(q["question"], str) or not q["question"].strip():
                    raise ValueError("Question text is empty.")
                if not isinstance(q["options"], list) or len(q["options"]) != 4:
                    raise ValueError("Each question must contain exactly four options.")
                if len(set(q["options"])) != 4:
                    raise ValueError("Duplicate answer options were detected.")
                if q["correct_answer"] not in q["options"]:
                    raise ValueError("The correct answer does not match any provided option.")
                if not isinstance(q["explanation"], str) or not q["explanation"].strip():
                    raise ValueError("Explanation text is missing.")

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
        st.error("Invalid JSON response received. Please try again.")
    except Exception as e:
        progress.empty()
        status.empty()
        st.error(f"Unable to generate assessment: {e}")

    return None

# =====================================================
# HOME SCREEN
# =====================================================

if st.session_state.quiz_data is None:

    st.markdown(
        '<div class="hero-card">'
        '<div class="hero-badge">AI-Powered Assessment Engine</div>'
        '<div class="hero-title">Precision Practice for Any Subject.</div>'
        '<div class="hero-description">'
        'Generate structured multiple-choice assessments from any topic or syllabus in seconds, complete with automated grading and detailed explanations.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)
    features = [
        ("01", "Flexible Scope", "Enter any subject, chapter, technical concept, or study outline."),
        ("02", "Calibrated Difficulty", "Scale assessments from foundational recall to advanced application."),
        ("03", "Actionable Review", "Receive instant scoring paired with concise answer explanations.")
    ]

    for column, feature in zip([col1, col2, col3], features):
        with column:
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="feature-index">{feature[0]}</div>'
                f'<div class="feature-title">{feature[1]}</div>'
                f'<div class="feature-description">{feature[2]}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.write("")
    st.write("")

    with st.container(border=True):
        st.markdown('<div class="section-heading">Configure Assessment</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-description">Specify your topic and parameters to generate a new quiz session.</div>',
            unsafe_allow_html=True
        )

        topic = st.text_area(
            "Topic or Study Material",
            placeholder="e.g., Python OOP Concepts, Database Normalization, Operating Systems, Linear Algebra...",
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
        generate_clicked = st.button("Generate Assessment", use_container_width=True)

    if generate_clicked:
        if not topic.strip():
            st.warning("Please enter a topic before generating your assessment.")
        else:
            with st.spinner("Preparing assessment questions..."):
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
        st.markdown('<div class="section-heading">Active Assessment</div>', unsafe_allow_html=True)
    with top_col2:
        if st.button("Change Topic", type="secondary", use_container_width=True):
            reset_quiz()
            st.rerun()

    st.markdown(
        f'<div class="meta-bar">'
        f'<div class="meta-pill">Topic:<span>{html.escape(st.session_state.quiz_topic, quote=False)}</span></div>'
        f'<div class="meta-pill">Difficulty:<span>{html.escape(st.session_state.quiz_difficulty, quote=False)}</span></div>'
        f'<div class="meta-pill">Questions:<span>{len(questions)}</span></div>'
        f'</div>',
        unsafe_allow_html=True
    )

    with st.form("quiz_form"):
        selected_answers = {}

        for index, q in enumerate(questions):
            st.markdown(
                f'<div class="question-header">'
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
        submitted = st.form_submit_button("Submit Assessment", use_container_width=True)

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

    st.markdown('<div class="section-heading">Assessment Summary</div>', unsafe_allow_html=True)

    st.markdown(
        f'<div class="result-hero">'
        f'<div class="result-score">{percentage:.0f}%</div>'
        f'<h2 style="margin-top: 10px; margin-bottom: 4px; font-weight: 700;">Assessment Completed</h2>'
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
        st.success("Perfect score. All questions answered correctly.")
    elif percentage >= 80:
        st.success("Strong performance. Solid command of the material.")
    elif percentage >= 60:
        st.info("Satisfactory result. Review the explanations below to address gaps.")
    else:
        st.warning("Additional review recommended. Consult the explanations below to strengthen these concepts.")

    st.divider()

    st.markdown('<div class="section-heading">Detailed Answer Review</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">Review each response alongside the correct answer and explanation.</div>',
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
            answer_html = f'<div class="correct-box">Correct — Your Answer: {safe_user}</div>'
        else:
            answer_html = (
                f'<div class="wrong-box">Incorrect — Your Answer: {safe_user}</div>'
                f'<div class="correct-box">Correct Answer: {safe_correct}</div>'
            )

        review_html = (
            f'<div class="review-card">'
            f'<div class="question-number">Question {index + 1}</div>'
            f'<div class="question-text">{safe_question}</div>'
            f'{answer_html}'
            f'<div class="explanation"><b>Explanation:</b> {safe_explanation}</div>'
            f'</div>'
        )

        st.markdown(review_html, unsafe_allow_html=True)

    st.write("")
    if st.button("Start New Assessment", use_container_width=True):
        reset_quiz()
        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.markdown(
    '<div class="footer">'
    '<div class="footer-brand">QUIZERO AI</div>'
    'Structured Assessment Platform &nbsp;|&nbsp; &copy; 2026 Quizero AI'
    '</div>',
    unsafe_allow_html=True
)
