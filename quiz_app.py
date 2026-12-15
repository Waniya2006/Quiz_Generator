```python
import os
import json
import re
import streamlit as st
from groq import Groq


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Quizero AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# THEME
# ---------------------------------------------------------
if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

with st.sidebar:
    st.markdown("## Quizero AI")
    st.caption("LEARN SMARTER. TEST BETTER.")
    selected_theme = st.radio(
        "Appearance",
        ["Dark", "Light"],
        index=0 if st.session_state.theme == "Dark" else 1,
        horizontal=True,
    )
    st.session_state.theme = selected_theme

DARK = st.session_state.theme == "Dark"

if DARK:
    page_bg = "#0b1020"
    panel_bg = "#141b2f"
    card_bg = "#18223a"
    text_color = "#f4f5fb"
    muted_color = "#a6aec4"
    border_color = "rgba(164, 153, 255, 0.18)"
    input_bg = "#111a2d"
    accent = "#9b7bff"
    accent2 = "#7048e8"
    soft_accent = "rgba(155, 123, 255, 0.13)"
else:
    page_bg = "#f7f5ff"
    panel_bg = "#ffffff"
    card_bg = "#ffffff"
    text_color = "#24213a"
    muted_color = "#706b83"
    border_color = "rgba(112, 72, 232, 0.18)"
    input_bg = "#ffffff"
    accent = "#7954e8"
    accent2 = "#a58af8"
    soft_accent = "rgba(121, 84, 232, 0.09)"


# ---------------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------------
st.markdown(
    f"""
    <style>
    :root {{
        --page-bg: {page_bg};
        --panel-bg: {panel_bg};
        --card-bg: {card_bg};
        --text-color: {text_color};
        --muted-color: {muted_color};
        --border-color: {border_color};
        --input-bg: {input_bg};
        --accent: {accent};
        --accent-2: {accent2};
        --soft-accent: {soft_accent};
    }}

    html, body, [data-testid="stAppViewContainer"] {{
        background: var(--page-bg);
        color: var(--text-color);
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stSidebar"] {{
        background: var(--panel-bg);
        border-right: 1px solid var(--border-color);
    }}

    [data-testid="stSidebar"] * {{
        color: var(--text-color);
    }}

    .block-container {{
        max-width: 1120px;
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }}

    h1, h2, h3, p, label, span, div {{
        color: var(--text-color);
    }}

    .brand-row {{
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 30px;
    }}

    .brand-logo {{
        width: 48px;
        height: 48px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 15px;
        color: white !important;
        font-size: 27px;
        font-weight: 800;
        background: linear-gradient(135deg, #a78bfa, #7048e8);
        box-shadow: 0 8px 24px rgba(112, 72, 232, 0.28);
    }}

    .brand-name {{
        font-size: 23px;
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -0.6px;
        color: var(--text-color) !important;
    }}

    .brand-tagline {{
        margin-top: 5px;
        font-size: 9px;
        letter-spacing: 2px;
        font-weight: 700;
        color: var(--muted-color) !important;
    }}

    .hero {{
        padding: 42px 38px;
        border: 1px solid var(--border-color);
        border-radius: 25px;
        background:
            radial-gradient(circle at 88% 15%, rgba(155, 123, 255, 0.20), transparent 32%),
            linear-gradient(135deg, var(--panel-bg), var(--card-bg));
        margin-bottom: 28px;
    }}

    .hero-badge {{
        display: inline-block;
        padding: 7px 12px;
        border-radius: 30px;
        background: var(--soft-accent);
        color: var(--accent) !important;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin-bottom: 18px;
    }}

    .hero-title {{
        font-size: clamp(34px, 5vw, 54px);
        font-weight: 850;
        line-height: 1.08;
        letter-spacing: -1.8px;
        color: var(--text-color) !important;
        margin: 0 0 15px 0;
    }}

    .hero-description {{
        max-width: 650px;
        color: var(--muted-color) !important;
        font-size: 16px;
        line-height: 1.7;
    }}

    .section-title {{
        font-size: 25px;
        font-weight: 800;
        letter-spacing: -0.5px;
        margin: 8px 0 5px 0;
    }}

    .section-description {{
        color: var(--muted-color) !important;
        margin-bottom: 20px;
    }}

    .feature-card {{
        height: 100%;
        min-height: 145px;
        padding: 20px;
        border-radius: 18px;
        background: var(--card-bg);
        border: 1px solid var(--border-color);
    }}

    .feature-icon {{
        font-size: 24px;
        margin-bottom: 12px;
    }}

    .feature-title {{
        font-size: 15px;
        font-weight: 750;
        margin-bottom: 6px;
    }}

    .feature-description {{
        font-size: 13px;
        line-height: 1.5;
        color: var(--muted-color) !important;
    }}

    .quiz-panel {{
        padding: 24px;
        border: 1px solid var(--border-color);
        border-radius: 20px;
        background: var(--panel-bg);
        margin-top: 25px;
        margin-bottom: 25px;
    }}

    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextInput"] input {{
        background: var(--input-bg) !important;
        color: var(--text-color) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 12px !important;
    }}

    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background: var(--input-bg);
        border-color: var(--border-color);
    }}

    div[data-testid="stSlider"] {{
        padding-top: 8px;
    }}

    .stButton > button,
    .stFormSubmitButton > button {{
        border: 0 !important;
        border-radius: 12px !important;
        min-height: 44px;
        font-weight: 750 !important;
        color: white !important;
        background: linear-gradient(135deg, #9b7bff, #7048e8) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 8px 22px rgba(112, 72, 232, 0.25);
    }}

    .question-card {{
        padding: 18px 20px;
        border-radius: 16px;
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        margin: 16px 0 8px 0;
    }}

    .question-number {{
        color: var(--accent) !important;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }}

    .question-text {{
        font-size: 17px;
        font-weight: 700;
        line-height: 1.5;
    }}

    .result-card {{
        padding: 22px;
        border-radius: 18px;
        background: var(--card-bg);
        border: 1px solid var(--border-color);
        text-align: center;
    }}

    .result-value {{
        font-size: 32px;
        font-weight: 850;
        color: var(--accent) !important;
    }}

        .result-label {{
        color: var(--muted-color) !important;
        font-size: 13px;
    }}

    .feedback-box {{
        padding: 17px 20px;
        border-radius: 15px;
        background: var(--soft-accent);
        border: 1px solid var(--border-color);
        margin: 18px 0;
    }}

    .footer {{
        text-align: center;
        color: var(--muted-color) !important;
        font-size: 12px;
        line-height: 1.8;
        padding-top: 28px;
        margin-top: 40px;
        border-top: 1px solid var(--border-color);
    }}

    [data-testid="stMarkdownContainer"] a {{
        color: var(--accent);
    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# BRANDING AND HERO
# ---------------------------------------------------------
st.markdown(
    """
    <div class="brand-row">
        <div class="brand-logo">Q</div>
        <div>
            <div class="brand-name">Quizero AI</div>
            <div class="brand-tagline">LEARN SMARTER. TEST BETTER.</div>
        </div>
    </div>

    <div class="hero">
        <div class="hero-badge">AI-POWERED LEARNING</div>
        <div class="hero-title">Make Knowledge<br>Your Strength.</div>
        <div class="hero-description">
            Create personalized quizzes, challenge your knowledge
            and turn every practice session into progress.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# FEATURE CARDS
# ---------------------------------------------------------
st.markdown(
    """
    <div class="section-title">Create Your Quiz</div>
    <div class="section-description">
        Choose your topic and customize your learning experience.
    </div>
    """,
    unsafe_allow_html=True,
)

feature_cols = st.columns(3)
features = [
    ("📚", "Any Topic", "Practice any subject or study topic."),
    ("🎯", "Custom Difficulty", "Choose Easy, Medium or Hard."),
    ("📊", "Instant Results", "Check your score and review answers."),
]

for col, (icon, title, description) in zip(feature_cols, features):
    with col:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-description">{description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------
defaults = {
    "questions": [],
    "quiz_generated": False,
    "quiz_submitted": False,
    "last_topic": "",
    "last_difficulty": "Medium",
    "last_count": 10,
    "user_answers": {},
    "score_data": None,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------------------------------------------------
# GROQ HELPERS
# ---------------------------------------------------------
def get_groq_client():
    """Read the API key from Streamlit secrets or environment."""
    api_key = None

    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        api_key = None

    if not api_key:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing. Add it in Streamlit Cloud → App settings → Secrets."
        )

    return Groq(api_key=api_key)


def extract_json(text):
    """Extract JSON from a model response, including fenced responses."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            return json.loads(cleaned[start:end + 1])
        raise ValueError("The AI response was not valid JSON.")


def normalize_question(item):
    """Validate and standardize one MCQ."""
    if not isinstance(item, dict):
        raise ValueError("A question was not returned in the expected format.")

    question = str(item.get("question", "")).strip()
    options = item.get("options", [])
    answer = item.get("correct_answer", item.get("answer", ""))
    explanation = str(item.get("explanation", "")).strip()

    if not question or not isinstance(options, list) or len(options) != 4:
        raise ValueError("A question must have text and exactly four options.")

    options = [str(option).strip() for option in options]
    if any(not option for option in options):
        raise ValueError("One of the answer options is empty.")

    answer = str(answer).strip()

    # Also accept a 1-based or 0-based answer index from the model.
    if answer.isdigit():
        number = int(answer)
        if 0 <= number < 4:
            answer = options[number]
        elif 1 <= number <= 4:
            answer = options[number - 1]

    # Match answer text to an option, ignoring capitalization and spaces.
    matched = next(
        (option for option in options if option.casefold() == answer.casefold()),
        None,
    )
    if matched is None:
        raise ValueError("The correct answer must match one of the four options.")

    return {
        "question": question,
        "options": options,
        "correct_answer": matched,
        "explanation": explanation or "Review the concept and try again.",
    }


def generate_question_batch(client, topic, difficulty, batch_count):
    prompt = f"""
Create exactly {batch_count} original multiple-choice questions.

Topic: {topic}
Difficulty: {difficulty}

Rules:
- Every question must be relevant to the topic.
- Every question must have exactly four different options.
- Only one option must be correct.
- "correct_answer" must contain the exact text of the correct option.
- Include a clear, short explanation.
- Avoid duplicate questions.
- Return valid JSON only, with no markdown and no text outside JSON.

Required JSON structure:
{{
  "questions": [
    {{
      "question": "Question text",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": "Exact correct option text",
      "explanation": "Why this answer is correct"
    }}
  ]
}}
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You create accurate educational multiple-choice quizzes. Follow the requested JSON format exactly.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.5,
        max_completion_tokens=7000,
    )

    response_text = response.choices[0].message.content or ""
    data = extract_json(response_text)

    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list):
        raise ValueError("The AI did not return a questions list.")

    normalized = [normalize_question(question) for question in questions]
    if len(normalized) != batch_count:
        raise ValueError(
            f"The AI returned {len(normalized)} questions instead of {batch_count}. Please try again."
        )

    return normalized


def generate_quiz(topic, difficulty, total_count):
    client = get_groq_client()
    all_questions = []
    batch_size = 10
    total_batches = (total_count + batch_size - 1) // batch_size

    progress = st.progress(0)
    status = st.empty()

    for batch_number in range(total_batches):
        remaining = total_count - len(all_questions)
        current_batch_size = min(batch_size, remaining)

        status.info(
            f"Creating question batch {batch_number + 1} of {total_batches}..."
        )

        batch = generate_question_batch(
            client, topic, difficulty, current_batch_size
        )
        all_questions.extend(batch)
        progress.progress((batch_number + 1) / total_batches)

    status.success("Your quiz is ready!")
    return all_questions

# ---------------------------------------------------------
# QUIZ SETUP
# ---------------------------------------------------------
st.markdown('<div class="quiz-panel">', unsafe_allow_html=True)
st.markdown("### Quiz Details")

topic = st.text_area(
    "Enter your topic",
    placeholder="For example: Python, Database Management Systems, Operating Systems...",
    height=100,
    key="topic_input",
)

settings_col1, settings_col2 = st.columns(2)

with settings_col1:
    question_count = st.slider(
        "Number of Questions",
        min_value=3,
        max_value=50,
        value=10,
        step=1,
    )
    st.caption("Generate between 3 and 50 multiple-choice questions.")

with settings_col2:
    difficulty = st.selectbox(
        "Difficulty Level",
        ["Easy", "Medium", "Hard"],
        index=1,
    )

generate_clicked = st.button(
    "✨  Generate My Quiz",
    use_container_width=True,
)

st.markdown("</div>", unsafe_allow_html=True)


if generate_clicked:
    if not topic.strip():
        st.warning("Please enter a topic before generating your quiz.")
    else:
        try:
            with st.spinner("Preparing your personalized quiz..."):
                questions = generate_quiz(
                    topic.strip(),
                    difficulty,
                    question_count,
                )

            st.session_state.questions = questions
            st.session_state.quiz_generated = True
            st.session_state.quiz_submitted = False
            st.session_state.last_topic = topic.strip()
            st.session_state.last_difficulty = difficulty
            st.session_state.last_count = question_count
            st.session_state.user_answers = {}
            st.session_state.score_data = None
            st.rerun()

        except Exception as error:
            st.error(f"Could not generate the quiz: {error}")


# ---------------------------------------------------------
# QUIZ FORM
# ---------------------------------------------------------
if st.session_state.quiz_generated and not st.session_state.quiz_submitted:
    st.divider()
    st.markdown("## Your Quiz")
    st.caption(
        f"Topic: {st.session_state.last_topic}  •  "
        f"Difficulty: {st.session_state.last_difficulty}  •  "
        f"{len(st.session_state.questions)} questions"
    )

    with st.form("quiz_form"):
        answers = {}

        for index, question in enumerate(st.session_state.questions):
            st.markdown(
                f"""
                <div class="question-card">
                    <div class="question-number">QUESTION {index + 1}</div>
                    <div class="question-text">{question["question"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            answers[index] = st.radio(
                f"Choose your answer for Question {index + 1}",
                question["options"],
                index=None,
                key=f"answer_{index}",
                label_visibility="collapsed",
            )

        submitted = st.form_submit_button(
            "Submit Quiz",
            use_container_width=True,
        )

    if submitted:
        unanswered = [
            index + 1 for index, answer in answers.items() if answer is None
        ]

        if unanswered:
            st.warning(
                "Please answer all questions before submitting. "
                f"Unanswered question numbers: {', '.join(map(str, unanswered))}"
            )
        else:
            correct_count = sum(
                1
                for index, question in enumerate(st.session_state.questions)
                if answers[index] == question["correct_answer"]
            )
            total = len(st.session_state.questions)
            percentage = round((correct_count / total) * 100, 1)

            st.session_state.user_answers = answers
            st.session_state.score_data = {
                "correct": correct_count,
                "wrong": total - correct_count,
                "total": total,
                "percentage": percentage,
            }
            st.session_state.quiz_submitted = True
            st.rerun()


# ---------------------------------------------------------
# RESULTS AND ANSWER REVIEW
# ---------------------------------------------------------
if st.session_state.quiz_submitted and st.session_state.score_data:
    result = st.session_state.score_data
    st.divider()
    st.markdown("## Quiz Results")

    result_cols = st.columns(4)
    metrics = [
        (f'{result["percentage"]}%', "Your Score"),
        (str(result["correct"]), "Correct Answers"),
        (str(result["wrong"]), "Wrong Answers"),
        (str(result["total"]), "Total Questions"),
    ]

    for col, (value, label) in zip(result_cols, metrics):
        with col:
            st.markdown(
                f"""
                <div class="result-card">
                    <div class="result-value">{value}</div>
                    <div class="result-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    percentage = result["percentage"]
    if percentage >= 80:
        feedback = "Excellent work! You have a strong understanding of this topic."
    elif percentage >= 60:
        feedback = "Good effort! Review the explanations to strengthen your knowledge."
    elif percentage >= 40:
        feedback = "You are making progress. Practice the topic again and review the answers."
    else:
        feedback = "Keep practicing. Start with the explanations and try another quiz."

    st.markdown(
        f'<div class="feedback-box"><strong>Performance Feedback</strong><br>{feedback}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("### Review Your Answers")

    for index, question in enumerate(st.session_state.questions):
        user_answer = st.session_state.user_answers.get(index)
        correct_answer = question["correct_answer"]
        is_correct = user_answer == correct_answer

        if is_correct:
            st.success(f"Question {index + 1}: Correct")
        else:
            st.error(f"Question {index + 1}: Incorrect")

        st.markdown(f"**{question['question']}**")
        st.write(f"Your answer: {user_answer}")
        st.write(f"Correct answer: {correct_answer}")
        st.info(f"Explanation: {question['explanation']}")
        st.divider()

    if st.button("↻  Start a New Quiz", use_container_width=True):
        for index in range(len(st.session_state.questions)):
            st.session_state.pop(f"answer_{index}", None)

        st.session_state.questions = []
        st.session_state.quiz_generated = False
        st.session_state.quiz_submitted = False
        st.session_state.user_answers = {}
        st.session_state.score_data = None
        st.rerun()


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown(
    """
    <div class="footer">
        <strong>QUIZERO AI</strong><br>
        Learn Smarter. Test Better.<br>
        Made with care for smarter learning.<br>
        © 2026 Quizero AI
    </div>
    """,
    unsafe_allow_html=True,
)
