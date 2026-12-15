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
    page_title="Quizero AI | Smart Quiz Platform",
    page_icon="✨",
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
# THEME CONFIGURATION
# =====================================================

THEMES = {
    "Dark": {
        "bg": "#090D16",
        "sidebar": "#0F1624",
        "card": "#131C2E",
        "card2": "#1A253B",
        "option_bg": "#172236",
        "option_hover": "#202E4A",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "border": "#26334D",
        "accent": "#8B5CF6",
        "accent2": "#3B82F6",
        "input": "#0F1624",
        "success": "#10B981",
        "success_bg": "rgba(16, 185, 129, 0.12)",
        "danger": "#F43F5E",
        "danger_bg": "rgba(244, 63, 94, 0.12)",
        "warning": "#F59E0B",
        "shadow": "0 10px 30px -10px rgba(0, 0, 0, 0.5)",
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
        "accent": "#7C3AED",
        "accent2": "#2563EB",
        "input": "#FFFFFF",
        "success": "#059669",
        "success_bg": "rgba(5, 150, 105, 0.10)",
        "danger": "#E11D48",
        "danger_bg": "rgba(225, 29, 72, 0.10)",
        "warning": "#D97706",
        "shadow": "0 10px 25px -5px rgba(15, 23, 42, 0.06)",
    }
}

C = THEMES[st.session_state.theme]

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    .stApp {{
        background-color: {C["bg"]};
        color: {C["text"]};
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stSidebar"] {{
        background-color: {C["sidebar"]};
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
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }}

    /* BRANDING */
    .brand-wrapper {{
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 6px 0 14px 0;
    }}

    .brand-mark {{
        width: 44px;
        height: 44px;
        min-width: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, {C["accent"]}, {C["accent2"]});
        color: #FFFFFF !important;
        font-size: 24px;
        font-weight: 800;
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.35);
    }}

    .brand-name {{
        font-size: 21px;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: {C["text"]};
        line-height: 1.1;
    }}

    .brand-tagline {{
        font-size: 10px;
        letter-spacing: 1.2px;
        font-weight: 700;
        color: {C["muted"]};
        margin-top: 4px;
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
        font-size: 13.5px;
        color: {C["text"]};
        padding: 6px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }}

    /* HERO SECTION */
    .hero {{
        background: linear-gradient(135deg, {C["card"]}, {C["card2"]});
        border: 1px solid {C["border"]};
        border-radius: 20px;
        padding: 36px 24px;
        text-align: center;
        margin-bottom: 28px;
        box-shadow: {C["shadow"]};
    }}

    .hero-badge {{
        display: inline-block;
        padding: 6px 14px;
        border-radius: 999px;
        background: {C["bg"]};
        border: 1px solid {C["border"]};
        color: {C["accent"]};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.2px;
    }}

    .hero-title {{
        font-size: clamp(28px, 4.5vw, 44px);
        font-weight: 800;
        letter-spacing: -1.2px;
        line-height: 1.15;
        margin-top: 16px;
        background: linear-gradient(90deg, {C["accent"]}, {C["accent2"]});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .hero-description {{
        color: {C["muted"]};
        font-size: 15px;
        line-height: 1.6;
        max-width: 560px;
        margin: 12px auto 0 auto;
    }}

    /* SECTION HEADINGS */
    .section-heading {{
        font-size: 22px;
        font-weight: 800;
        letter-spacing: -0.4px;
        color: {C["text"]};
        margin-bottom: 4px;
    }}

    .section-description {{
        font-size: 14px;
        color: {C["muted"]};
        margin-bottom: 20px;
    }}

    /* FEATURE CARDS */
    .feature-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 16px;
        padding: 20px;
        height: 100%;
        box-shadow: {C["shadow"]};
        transition: transform 0.2s ease, border-color 0.2s ease;
    }}

    .feature-card:hover {{
        transform: translateY(-3px);
        border-color: {C["accent"]};
    }}

    .feature-icon {{
        font-size: 24px;
        margin-bottom: 10px;
    }}

    .feature-title {{
        color: {C["text"]};
        font-size: 15px;
        font-weight: 700;
    }}

    .feature-description {{
        color: {C["muted"]};
        font-size: 13px;
        line-height: 1.5;
        margin-top: 6px;
    }}

    /* QUIZ META PILLS */
    .meta-bar {{
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 22px;
    }}

    .meta-pill {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        color: {C["text"]};
    }}

    .meta-pill span {{
        color: {C["accent"]};
        font-weight: 700;
    }}

    /* QUESTION CARDS */
    .question-header {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-bottom: none;
        border-radius: 16px 16px 0 0;
        padding: 20px 22px 14px 22px;
        margin-top: 18px;
    }}

    .question-number {{
        color: {C["accent"]};
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }}

    .question-text {{
        color: {C["text"]};
        font-size: 16.5px;
        font-weight: 700;
        line-height: 1.55;
        margin-top: 8px;
    }}

    /* RADIO OPTIONS BOXED STYLING */
    div[data-testid="stRadio"] > div[role="radiogroup"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-top: none;
        border-radius: 0 0 16px 16px;
        padding: 6px 22px 22px 22px;
        gap: 10px;
        box-shadow: {C["shadow"]};
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] > label {{
        background: {C["option_bg"]};
        border: 1px solid {C["border"]};
        border-radius: 12px;
        padding: 12px 16px !important;
        margin: 0 !important;
        width: 100%;
        cursor: pointer;
        transition: all 0.15s ease;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {{
        background: {C["option_hover"]};
        border-color: {C["accent"]};
    }}

    /* Sidebar radio fix so sidebar theme toggle stays compact */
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
    }}

    /* RESULTS */
    .result-hero {{
        background: linear-gradient(135deg, {C["card"]}, {C["card2"]});
        border: 1px solid {C["border"]};
        border-radius: 20px;
        padding: 36px 20px;
        text-align: center;
        margin: 16px 0 24px 0;
        box-shadow: {C["shadow"]};
    }}

    .result-score {{
        font-size: 60px;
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

    .review-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 16px;
        padding: 22px;
        margin: 16px 0;
        box-shadow: {C["shadow"]};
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
        background: {C["card2"]};
        border-radius: 10px;
        padding: 14px 16px;
        color: {C["text"]};
        font-size: 13.5px;
        line-height: 1.65;
        margin-top: 14px;
    }}

    /* INPUTS & CONTAINERS */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]} !important;
        border-radius: 18px !important;
        padding: 8px;
        box-shadow: {C["shadow"]};
    }}

    .stTextArea textarea,
    .stTextInput input {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        border-radius: 12px !important;
        font-size: 14.5px !important;
    }}

    .stTextArea textarea:focus {{
        border-color: {C["accent"]} !important;
        box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.2) !important;
    }}

    .stSelectbox div[data-baseweb="select"] > div {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border-color: {C["border"]} !important;
        border-radius: 12px !important;
    }}

    /* BUTTONS */
    .stButton > button,
    .stFormSubmitButton > button {{
        background: linear-gradient(100deg, {C["accent"]}, {C["accent2"]});
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        min-height: 48px;
        font-size: 15px !important;
        font-weight: 700 !important;
        box-shadow: 0 6px 18px rgba(124, 58, 237, 0.28);
        transition: all 0.2s ease;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 8px 22px rgba(124, 58, 237, 0.4);
        opacity: 0.95;
    }}

    /* Secondary Button (Back button) */
    button[kind="secondary"] {{
        background: {C["card"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        box-shadow: none !important;
        min-height: 40px !important;
        font-size: 13.5px !important;
    }}

    button[kind="secondary"]:hover {{
        border-color: {C["accent"]} !important;
        color: {C["accent"]} !important;
    }}

    /* METRICS */
    [data-testid="stMetric"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: {C["shadow"]};
    }}

    [data-testid="stMetricLabel"] {{
        color: {C["muted"]};
        font-weight: 600;
    }}

    [data-testid="stMetricValue"] {{
        color: {C["text"]};
        font-weight: 800;
    }}

    /* FOOTER */
    .footer {{
        text-align: center;
        color: {C["muted"]};
        padding: 40px 0 10px;
        font-size: 12.5px;
        line-height: 1.8;
        border-top: 1px solid {C["border"]};
        margin-top: 40px;
    }}

    .footer-brand {{
        color: {C["accent"]};
        font-size: 15px;
        font-weight: 800;
        letter-spacing: 0.5px;
    }}

    /* MOBILE RESPONSIVENESS */
    @media (max-width: 640px) {{
        .block-container {{
            padding-top: 1rem;
        }}
        .hero {{
            padding: 26px 16px;
        }}
        .feature-card {{
            margin-bottom: 12px;
        }}
        .result-score {{
            font-size: 46px;
        }}
        .question-header {{
            padding: 16px 16px 10px 16px;
        }}
        div[data-testid="stRadio"] > div[role="radiogroup"] {{
            padding: 6px 16px 16px 16px;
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
        """
        <div class="brand-wrapper">
            <div class="brand-mark">Q</div>
            <div>
                <div class="brand-name">Quizero AI</div>
                <div class="brand-tagline">LEARN SMARTER. TEST BETTER.</div>
            </div>
        </div>
        """,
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
        """
        <div class="side-item">📚 Create quizzes on any topic</div>
        <div class="side-item">🎯 Custom difficulty levels</div>
        <div class="side-item">📝 Practice up to 50 MCQs</div>
        <div class="side-item">📊 Instant score analytics</div>
        <div class="side-item">💡 Detailed explanations</div>
        """,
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
        """
        <div class="hero">
            <div class="hero-badge">✨ AI-POWERED LEARNING PLATFORM</div>
            <div class="hero-title">Make Knowledge Your Strength.</div>
            <div class="hero-description">
                Generate tailored multiple-choice quizzes on any subject in seconds, test your understanding, and master concepts with instant feedback.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)
    features = [
        ("📚", "Any Topic", "Enter any subject, syllabus chapter, or programming concept."),
        ("🎯", "Custom Difficulty", "Scale questions from beginner-friendly to exam-level."),
        ("📊", "Instant Insights", "Get immediate grading with step-by-step explanations.")
    ]

    for column, feature in zip([col1, col2, col3], features):
        with column:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{feature[0]}</div>
                    <div class="feature-title">{feature[1]}</div>
                    <div class="feature-description">{feature[2]}</div>
                </div>
                """,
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
        generate_clicked = st.button("✨ Generate Quiz", use_container_width=True)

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
        if st.button("← Change Topic", type="secondary", use_container_width=True):
            reset_quiz()
            st.rerun()

    st.markdown(
        f"""
        <div class="meta-bar">
            <div class="meta-pill">Topic: <span>{html.escape(st.session_state.quiz_topic)}</span></div>
            <div class="meta-pill">Difficulty: <span>{html.escape(st.session_state.quiz_difficulty)}</span></div>
            <div class="meta-pill">Questions: <span>{len(questions)}</span></div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("quiz_form"):
        selected_answers = {}

        for index, q in enumerate(questions):
            st.markdown(
                f"""
                <div class="question-header">
                    <div class="question-number">Question {index + 1} of {len(questions)}</div>
                    <div class="question-text">{html.escape(q["question"])}</div>
                </div>
                """,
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
        submitted = st.form_submit_button("✅ Submit My Answers", use_container_width=True)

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
        f"""
        <div class="result-hero">
            <div class="result-score">{percentage:.0f}%</div>
            <h2 style="margin-top: 10px; margin-bottom: 4px;">Quiz Completed!</h2>
            <div class="result-subtitle">
                You answered <b>{correct}</b> out of <b>{total}</b> questions correctly.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Questions", total)
    col2.metric("Correct Answers", correct)
    col3.metric("Incorrect Answers", wrong)

    st.write("")
    st.progress(percentage / 100)

    if percentage == 100:
        st.success("Outstanding! Perfect score! 🎉")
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

        safe_question = html.escape(q["question"])
        safe_user = html.escape(user_answer)
        safe_correct = html.escape(correct_answer)
        safe_explanation = html.escape(q["explanation"])

        if is_correct:
            answer_html = f'<div class="correct-box">✓ Your Answer: {safe_user}</div>'
        else:
            answer_html = f"""
            <div class="wrong-box">✗ Your Answer: {safe_user}</div>
            <div class="correct-box">✓ Correct Answer: {safe_correct}</div>
            """

        st.markdown(
            f"""
            <div class="review-card">
                <div class="question-number">Question {index + 1}</div>
                <div class="question-text">{safe_question}</div>
                {answer_html}
                <div class="explanation">
                    <b>Explanation:</b> {safe_explanation}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    if st.button("↻ Start a New Quiz", use_container_width=True):
        reset_quiz()
        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.markdown(
    """
    <div class="footer">
        <div class="footer-brand">QUIZERO AI</div>
        Learn Smarter. Test Better. &nbsp;•&nbsp; © 2026 Quizero AI
    </div>
    """,
    unsafe_allow_html=True
)
