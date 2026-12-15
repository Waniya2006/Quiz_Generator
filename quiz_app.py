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
        "bg": "#0B1020",
        "sidebar": "#10182B",
        "card": "#151F35",
        "card2": "#1C2943",
        "text": "#F5F3FF",
        "muted": "#A5B0C6",
        "border": "#2B3956",
        "accent": "#9875F5",
        "accent2": "#6D8BFF",
        "input": "#111A2D",
        "success": "#25C995",
        "danger": "#FF647C",
        "warning": "#F5B942",
    },

    "Light": {
        "bg": "#F6F4FC",
        "sidebar": "#FFFFFF",
        "card": "#FFFFFF",
        "card2": "#F0ECFF",
        "text": "#241B3B",
        "muted": "#716A85",
        "border": "#E3DCF4",
        "accent": "#7656D8",
        "accent2": "#647FEA",
        "input": "#FFFFFF",
        "success": "#12845F",
        "danger": "#D9435D",
        "warning": "#A76A0B",
    }
}

C = THEMES[st.session_state.theme]

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown(
    f"""
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    .stApp {{
        background: {C["bg"]};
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

    h1, h2, h3, h4, p, label {{
        color: {C["text"]};
    }}

    .block-container {{
        max-width: 1150px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }}

    /* BRANDING */

    .brand-wrapper {{
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 8px 0 18px 0;
    }}

    .brand-mark {{
        width: 48px;
        height: 48px;
        min-width: 48px;
        border-radius: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(
            135deg,
            {C["accent"]},
            {C["accent2"]}
        );
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 800;
        box-shadow: 0 5px 18px rgba(118, 86, 216, 0.25);
    }}

    .brand-name {{
        font-size: 23px;
        font-weight: 800;
        letter-spacing: -1px;
        color: {C["text"]};
        line-height: 1.2;
    }}

    .brand-tagline {{
        font-size: 9px;
        letter-spacing: 1.3px;
        font-weight: 700;
        color: {C["muted"]};
        margin-top: 5px;
    }}

    .side-label {{
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.3px;
        color: {C["muted"]};
        text-transform: uppercase;
        margin-top: 10px;
    }}

    /* HERO SECTION */

    .hero {{
        background: linear-gradient(
            135deg,
            {C["card"]},
            {C["card2"]}
        );
        border: 1px solid {C["border"]};
        border-radius: 23px;
        padding: 48px 22px;
        text-align: center;
        margin-bottom: 32px;
        position: relative;
        overflow: hidden;
    }}

    .hero-badge {{
        display: inline-block;
        padding: 8px 15px;
        border-radius: 30px;
        background: {C["card2"]};
        color: {C["accent"]};
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.5px;
    }}

    .hero-title {{
        font-size: clamp(32px, 5vw, 49px);
        font-weight: 800;
        letter-spacing: -1.8px;
        line-height: 1.2;
        margin-top: 20px;
        background: linear-gradient(
            90deg,
            {C["accent"]},
            {C["accent2"]}
        );
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .hero-description {{
        color: {C["muted"]};
        font-size: 14px;
        line-height: 1.9;
        margin-top: 15px;
    }}

    /* SECTION HEADINGS */

    .section-heading {{
        font-size: 23px;
        font-weight: 800;
        margin-top: 10px;
        margin-bottom: 5px;
        color: {C["text"]};
    }}

    .section-description {{
        font-size: 13px;
        color: {C["muted"]};
        margin-bottom: 20px;
        line-height: 1.7;
    }}

    /* FEATURE CARDS */

    .feature-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 17px;
        padding: 21px;
        min-height: 145px;
        transition: 0.2s;
    }}

    .feature-icon {{
        font-size: 25px;
        margin-bottom: 13px;
    }}

    .feature-title {{
        color: {C["text"]};
        font-size: 14px;
        font-weight: 700;
    }}

    .feature-description {{
        color: {C["muted"]};
        font-size: 12px;
        line-height: 1.7;
        margin-top: 7px;
    }}

    /* QUESTION CARDS */

    .question-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 15px;
        padding: 20px;
        margin-top: 20px;
        margin-bottom: 10px;
    }}

    .question-number {{
        color: {C["accent"]};
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.2px;
    }}

    .question-text {{
        color: {C["text"]};
        font-size: 16px;
        font-weight: 650;
        line-height: 1.7;
        margin-top: 10px;
    }}

    /* RESULTS */

    .result-hero {{
        background: linear-gradient(
            135deg,
            {C["card2"]},
            {C["card"]}
        );
        border: 1px solid {C["border"]};
        border-radius: 21px;
        padding: 35px 20px;
        text-align: center;
        margin: 20px 0;
    }}

    .result-score {{
        font-size: 57px;
        font-weight: 800;
        color: {C["accent"]};
    }}

    .result-subtitle {{
        color: {C["muted"]};
        font-size: 14px;
        margin-top: 9px;
    }}

    .review-card {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 15px;
        padding: 20px;
        margin: 15px 0;
    }}

    .correct-box {{
        background: {C["card2"]};
        border-left: 4px solid {C["success"]};
        color: {C["success"]};
        border-radius: 8px;
        padding: 13px;
        margin-top: 12px;
        font-size: 13px;
        font-weight: 600;
        line-height: 1.7;
    }}

    .wrong-box {{
        background: {C["card2"]};
        border-left: 4px solid {C["danger"]};
        color: {C["danger"]};
        border-radius: 8px;
        padding: 13px;
        margin-top: 12px;
        font-size: 13px;
        font-weight: 600;
        line-height: 1.7;
    }}

    .explanation {{
        color: {C["muted"]};
        font-size: 13px;
        line-height: 1.8;
        margin-top: 15px;
    }}

    /* INPUTS */

    .stTextArea textarea,
    .stTextInput input {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border: 1px solid {C["border"]} !important;
        border-radius: 11px !important;
    }}

    .stTextArea textarea::placeholder {{
        color: {C["muted"]} !important;
    }}

    .stSelectbox div[data-baseweb="select"] > div {{
        background: {C["input"]} !important;
        color: {C["text"]} !important;
        border-color: {C["border"]} !important;
        border-radius: 10px !important;
    }}

    .stRadio label {{
        color: {C["text"]} !important;
    }}

    /* SLIDER */

    .stSlider [data-baseweb="slider"] {{
        color: {C["accent"]};
    }}

    /* BUTTONS */

    .stButton > button,
    .stFormSubmitButton > button {{
        background: linear-gradient(
            100deg,
            {C["accent"]},
            {C["accent2"]}
        );
        color: #FFFFFF !important;
        border: none;
        border-radius: 11px;
        min-height: 46px;
        font-weight: 700;
        transition: 0.2s;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        opacity: 0.88;
        border: none;
        color: #FFFFFF !important;
    }}

    /* METRICS */

    [data-testid="stMetric"] {{
        background: {C["card"]};
        border: 1px solid {C["border"]};
        border-radius: 14px;
        padding: 16px;
    }}

    [data-testid="stMetricLabel"] {{
        color: {C["muted"]};
    }}

    [data-testid="stMetricValue"] {{
        color: {C["text"]};
    }}

    /* PROGRESS */

    [data-testid="stProgressBar"] > div {{
        background-color: {C["border"]};
    }}

    [data-testid="stProgressBar"] > div > div {{
        background: linear-gradient(
            90deg,
            {C["accent"]},
            {C["accent2"]}
        );
    }}

    /* FOOTER */

    .footer {{
        text-align: center;
        color: {C["muted"]};
        padding: 38px 0 12px;
        font-size: 12px;
        line-height: 1.9;
    }}

    .footer-brand {{
        color: {C["accent"]};
        font-size: 16px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }}

    /* MOBILE */

    @media (max-width: 640px) {{

        .block-container {{
            padding-top: 1rem;
        }}

        .hero {{
            padding: 30px 14px;
        }}

        .hero-title {{
            font-size: 34px;
        }}

        .feature-card {{
            min-height: auto;
            margin-bottom: 10px;
        }}

        .result-score {{
            font-size: 44px;
        }}

        .question-card {{
            padding: 15px;
        }}

        .brand-name {{
            font-size: 21px;
        }}
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    # Unique Q branding

    st.markdown(
        """
        <div class="brand-wrapper">
            <div class="brand-mark">Q</div>
            <div>
                <div class="brand-name">Quizero AI</div>
                <div class="brand-tagline">
                    LEARN SMARTER. TEST BETTER.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="side-label">Appearance</div>',
        unsafe_allow_html=True
    )

    st.radio(
        "Select theme",
        ["Dark", "Light"],
        key="theme",
        horizontal=True,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<div class="side-label">Explore Quizero</div>',
        unsafe_allow_html=True
    )

    st.markdown("📚  Create quizzes on any topic")
    st.markdown("🎯  Choose your difficulty")
    st.markdown("📝  Practice up to 50 MCQs")
    st.markdown("📊  View your performance")
    st.markdown("💡  Learn through explanations")

    st.divider()

    st.markdown(
        '<div class="side-label">About Quizero</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "A smarter way to practice, test your knowledge "
        "and improve your learning."
    )

# =====================================================
# API KEY
# =====================================================

def get_api_key():

    try:
        key = st.secrets.get("GROQ_API_KEY", "")

        if key:
            return key.strip()

    except Exception:
        pass

    return os.getenv("GROQ_API_KEY", "").strip()

# =====================================================
# HERO SECTION
# =====================================================

st.markdown(
    """
    <div class="hero">

        <div class="hero-badge">
            AI-POWERED LEARNING
        </div>

        <div class="hero-title">
            Make Knowledge<br>
            Your Strength.
        </div>

        <div class="hero-description">
            Create personalized quizzes, challenge your knowledge
            <br>
            and turn every practice session into progress.
        </div>

    </div>
    """,
    unsafe_allow_html=True
)

# =====================================================
# QUIZ GENERATION FUNCTION
# =====================================================

def generate_quiz(topic, count, difficulty):

    api_key = get_api_key()

    if not api_key:
        st.error(
            "Quizero AI is not configured. "
            "Please contact the app administrator."
        )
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

            current_count = min(
                batch_size,
                count - start
            )

            status.info(
                f"Preparing your quiz: "
                f"{batch_number + 1} of {total_batches}"
            )

            prompt = f"""
You are an expert educational quiz generator.

Create exactly {current_count} NEW multiple-choice questions.

Topic: {topic}

Difficulty: {difficulty}

Requirements:

1. Generate exactly {current_count} questions.
2. Each question must have exactly four options.
3. Each question must have only one correct answer.
4. The correct answer must exactly match one option.
5. Provide a clear and useful explanation.
6. Questions must be relevant to the topic.
7. Avoid repeated questions.
8. Keep the difficulty consistent.
9. Return valid JSON only.
10. Do not include markdown or extra text.

Required JSON structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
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
                        "content": (
                            "You are a professional educational "
                            "quiz generator. Return valid JSON only."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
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

            if not isinstance(questions, list):
                raise ValueError("Invalid question list received.")

            if len(questions) != current_count:
                raise ValueError(
                    "AI returned an incorrect number of questions."
                )

            # Validate each question

            for q in questions:

                required_fields = [
                    "question",
                    "options",
                    "correct_answer",
                    "explanation"
                ]

                if not isinstance(q, dict):
                    raise ValueError("Invalid question format.")

                if not all(
                    field in q for field in required_fields
                ):
                    raise ValueError(
                        "A question is missing required information."
                    )

                if (
                    not isinstance(q["question"], str)
                    or not q["question"].strip()
                ):
                    raise ValueError("Question text is empty.")

                if not isinstance(q["options"], list):
                    raise ValueError("Invalid options format.")

                if len(q["options"]) != 4:
                    raise ValueError(
                        "Each question must have four options."
                    )

                if not all(
                    isinstance(option, str) and option.strip()
                    for option in q["options"]
                ):
                    raise ValueError("Invalid answer options.")

                if len(set(q["options"])) != 4:
                    raise ValueError("Duplicate options detected.")

                if q["correct_answer"] not in q["options"]:
                    raise ValueError(
                        "Correct answer does not match the options."
                    )

                if (
                    not isinstance(q["explanation"], str)
                    or not q["explanation"].strip()
                ):
                    raise ValueError("Explanation is missing.")

            all_questions.extend(questions)

            progress.progress(
                (batch_number + 1) / total_batches
            )

        progress.empty()
        status.empty()

        if len(all_questions) != count:
            raise ValueError(
                "The generated quiz does not contain the requested "
                "number of questions."
            )

        # Check duplicate questions

        normalized = [
            q["question"].strip().lower()
            for q in all_questions
        ]

        if len(set(normalized)) != len(normalized):
            raise ValueError(
                "Duplicate questions were generated. Please try again."
            )

        return {"questions": all_questions}

    except json.JSONDecodeError:

        progress.empty()
        status.empty()

        st.error(
            "AI returned an invalid response. Please try again."
        )

    except Exception as e:

        progress.empty()
        status.empty()

        st.error(
            f"Unable to generate quiz: {e}"
        )

    return None

# =====================================================
# HOME SCREEN
# =====================================================

if st.session_state.quiz_data is None:

    st.markdown(
        '<div class="section-heading">Create Your Quiz</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Choose your topic and customize your learning experience.'
        '</div>',
        unsafe_allow_html=True
    )

    # Feature cards

    col1, col2, col3 = st.columns(3)

    features = [
        (
            "📚",
            "Any Topic",
            "Practice any subject or study topic."
        ),
        (
            "🎯",
            "Custom Difficulty",
            "Choose Easy, Medium or Hard."
        ),
        (
            "📊",
            "Instant Results",
            "Check your score and review answers."
        )
    ]

    for column, feature in zip(
        [col1, col2, col3],
        features
    ):

        with column:

            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">
                        {feature[0]}
                    </div>

                    <div class="feature-title">
                        {feature[1]}
                    </div>

                    <div class="feature-description">
                        {feature[2]}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    # Quiz setup panel

    with st.container(border=True):

        st.markdown("### Quiz Details")

        topic = st.text_area(
            "What would you like to practice?",
            placeholder=(
                "Example: Python Programming, DBMS, "
                "Artificial Intelligence, Data Science..."
            ),
            height=120,
            key="topic_input"
        )

        col1, col2 = st.columns(2)

        with col1:

            count = st.slider(
                "Number of MCQs",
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

        st.caption(
            "Generate between 3 and 50 multiple-choice questions."
        )

        generate_clicked = st.button(
            "✨  Generate My Quiz",
            use_container_width=True
        )

    if generate_clicked:

        if not topic.strip():

            st.warning(
                "Please enter a topic before generating your quiz."
            )

        else:

            with st.spinner(
                "Quizero AI is preparing your quiz..."
            ):

                quiz = generate_quiz(
                    topic.strip(),
                    count,
                    difficulty
                )

            if quiz:

                st.session_state.quiz_data = quiz
                st.session_state.quiz_topic = topic.strip()
                st.session_state.quiz_difficulty = difficulty
                st.session_state.quiz_count = count
                st.session_state.submitted = False
                st.session_state.user_answers = {}

                # Clear previous answer selections

                for i in range(50):

                    key = f"answer_{i}"

                    if key in st.session_state:
                        del st.session_state[key]

                st.rerun()

# =====================================================
# QUIZ SCREEN
# =====================================================

if st.session_state.quiz_data is not None:

    questions = st.session_state.quiz_data["questions"]

    st.markdown(
        '<div class="section-heading">Your Quiz</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="section-description">
            Topic: {html.escape(st.session_state.quiz_topic)}
            &nbsp; | &nbsp;
            Difficulty: {html.escape(st.session_state.quiz_difficulty)}
            &nbsp; | &nbsp;
            Total Questions: {len(questions)}
        </div>
        """,
        unsafe_allow_html=True
    )

    # Answer form

    if not st.session_state.submitted:

        with st.form("quiz_form"):

            selected_answers = {}

            for index, q in enumerate(questions):

                st.markdown(
                    f"""
                    <div class="question-card">

                        <div class="question-number">
                            QUESTION {index + 1} / {len(questions)}
                        </div>

                        <div class="question-text">
                            {html.escape(q["question"])}
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True
                )

                selected_answers[index] = st.radio(
                    f"Choose your answer for Question {index + 1}",
                    q["options"],
                    index=None,
                    key=f"answer_{index}"
                )

            submitted = st.form_submit_button(
                "✅  Submit My Answers",
                use_container_width=True
            )

        if submitted:

            unanswered = [
                i + 1
                for i, answer in selected_answers.items()
                if answer is None
            ]

            if unanswered:

                st.warning(
                    "Please answer all questions before submitting. "
                    f"Unanswered questions: {unanswered}"
                )

            else:

                st.session_state.user_answers = selected_answers
                st.session_state.submitted = True

                st.rerun()

# =====================================================
# RESULTS SCREEN
# =====================================================

if (
    st.session_state.quiz_data is not None
    and st.session_state.submitted
):

    questions = st.session_state.quiz_data["questions"]

    correct = sum(
        1
        for index, q in enumerate(questions)
        if (
            st.session_state.user_answers[index]
            == q["correct_answer"]
        )
    )

    total = len(questions)
    wrong = total - correct

    percentage = (correct / total) * 100

    st.markdown(
        '<div class="section-heading">Your Results</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="result-hero">

            <div class="result-score">
                {percentage:.0f}%
            </div>

            <h2>Quiz Completed!</h2>

            <div class="result-subtitle">
                You scored {correct} out of {total} questions.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    # Result metrics

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Questions",
        total
    )

    col2.metric(
        "Correct Answers",
        correct
    )

    col3.metric(
        "Wrong Answers",
        wrong
    )

    # Performance

    st.markdown("### Performance")

    st.progress(percentage / 100)

    st.caption(
        f"Your final score is {percentage:.1f}%"
    )

    if percentage == 100:

        st.success(
            "Outstanding! You answered every question correctly! 🎉"
        )

    elif percentage >= 80:

        st.success(
            "Excellent work! You have a strong understanding of this topic."
        )

    elif percentage >= 60:

        st.success(
            "Good job! Keep practicing to improve further."
        )

    elif percentage >= 40:

        st.info(
            "Good effort! Review your mistakes and keep learning."
        )

    else:

        st.warning(
            "Keep practicing! Every attempt is a learning opportunity."
        )

    st.divider()

    # Answer review

    st.markdown(
        '<div class="section-heading">Review Your Answers</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Understand your mistakes and learn from every question.'
        '</div>',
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

            answer_html = f"""
            <div class="correct-box">
                ✓ Your Answer: {safe_user}
                <br>
                Correct!
            </div>
            """

        else:

            answer_html = f"""
            <div class="wrong-box">
                ✗ Your Answer: {safe_user}
            </div>

            <div class="correct-box">
                ✓ Correct Answer: {safe_correct}
            </div>
            """

        st.markdown(
            f"""
            <div class="review-card">

                <div class="question-number">
                    QUESTION {index + 1}
                </div>

                <div class="question-text">
                    {safe_question}
                </div>

                {answer_html}

                <div class="explanation">
                    <b>Explanation:</b>
                    <br>
                    {safe_explanation}
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # New quiz

    if st.button(
        "↻  Create a New Quiz",
        use_container_width=True
    ):

        st.session_state.quiz_data = None
        st.session_state.submitted = False
        st.session_state.user_answers = {}
        st.session_state.quiz_topic = ""
        st.session_state.quiz_difficulty = "Easy"
        st.session_state.quiz_count = 10

        for i in range(50):

            key = f"answer_{i}"

            if key in st.session_state:
                del st.session_state[key]

        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.markdown(
    """
    <div class="footer">

        <div class="footer-brand">
            QUIZERO AI
        </div>

        Learn Smarter. Test Better.

        <br><br>

        Made with care for smarter learning.

        <br>

        © 2026 Quizero AI

    </div>
    """,
    unsafe_allow_html=True
)
