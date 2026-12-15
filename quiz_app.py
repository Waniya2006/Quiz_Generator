import json
import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq


# Load environment variables
load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"


# Page Configuration
st.set_page_config(
    page_title="Quizero AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Session State
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"


# Sidebar Settings
with st.sidebar:

    st.markdown("## 🧠 Quizero AI")
    st.caption("Your AI-powered learning companion")

    st.divider()

    st.markdown("### 🎨 Appearance")

    st.radio(
        "Select Theme",
        ["Dark", "Light"],
        horizontal=True,
        key="theme"
    )

    st.divider()

    st.markdown("### ⚙️ Settings")

    api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Enter your Groq API key."
    )

    st.text_input(
        "AI Model",
        value=MODEL_NAME,
        disabled=True
    )

    st.markdown(
        "[Get your API Key](https://console.groq.com/keys)"
    )

    st.divider()

    st.markdown("### ✨ Features")
    st.write("• AI-generated quizzes")
    st.write("• Multiple difficulty levels")
    st.write("• Instant score calculation")
    st.write("• Detailed answer explanations")


# Theme Colors
if st.session_state.theme == "Dark":

    background = "#0B1020"
    sidebar = "#11182A"
    card = "#151D32"
    text = "#F1F5F9"
    muted = "#A8B3C7"
    border = "#293653"
    accent = "#8B6CEF"
    accent_light = "#C4B5FD"
    input_bg = "#151D32"
    input_text = "#FFFFFF"
    result_bg = "linear-gradient(120deg, #202C4B, #30245E)"

else:

    background = "#F5F3FF"
    sidebar = "#FFFFFF"
    card = "#FFFFFF"
    text = "#241B3B"
    muted = "#64748B"
    border = "#E2D9F3"
    accent = "#7656D8"
    accent_light = "#6D4CC3"
    input_bg = "#FFFFFF"
    input_text = "#241B3B"
    result_bg = "linear-gradient(120deg, #EDE9FE, #DDD6FE)"


# Custom CSS
st.markdown(f"""
<style>

    /* Main application */
    .stApp {{
        background-color: {background};
        color: {text};
    }}

    .block-container {{
        max-width: 1050px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}

    /* Text colors */
    h1, h2, h3, h4, p, label {{
        color: {text};
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {sidebar};
        border-right: 1px solid {border};
    }}

    /* Hero section */
    .hero {{
        background: linear-gradient(120deg, #171C3B, #30245E);
        padding: 35px;
        border-radius: 20px;
        border: 1px solid #443B78;
        margin-bottom: 30px;
    }}

    .hero h1 {{
        font-size: 42px;
        margin-bottom: 8px;
        color: #FFFFFF !important;
    }}

    .hero p {{
        color: #D5D0F3 !important;
        font-size: 16px;
    }}

    /* Section heading */
    .section-heading {{
        font-size: 25px;
        font-weight: 700;
        margin-top: 20px;
        margin-bottom: 5px;
        color: {text};
    }}

    /* Input fields */
    .stTextArea textarea {{
        background-color: {input_bg} !important;
        color: {input_text} !important;
        border: 1px solid {border} !important;
        border-radius: 10px !important;
        caret-color: {accent} !important;
        opacity: 1 !important;
        pointer-events: auto !important;
    }}

    .stTextArea textarea:focus {{
        border: 1px solid {accent} !important;
        box-shadow: 0 0 0 1px {accent} !important;
    }}

    .stTextArea textarea::placeholder {{
        color: {muted} !important;
        opacity: 1 !important;
    }}

    .stTextInput input {{
        background-color: {input_bg} !important;
        color: {input_text} !important;
        border: 1px solid {border} !important;
        border-radius: 10px !important;
        caret-color: {accent} !important;
    }}

    /* Select box */
    .stSelectbox div[data-baseweb="select"] > div {{
        background-color: {input_bg};
        border-color: {border};
        border-radius: 10px;
    }}

    /* Slider */
    .stSlider [data-baseweb="slider"] {{
        color: {accent};
    }}

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {{
        border-radius: 10px;
        font-weight: 600;
        min-height: 45px;
        border: 1px solid {accent};
        transition: 0.2s ease;
    }}

    .stButton > button[kind="primary"] {{
        background-color: {accent};
        color: #FFFFFF;
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {{
        border-color: {accent};
        color: {accent};
    }}

    /* Question cards */
    .question-card {{
        background-color: {card};
        padding: 22px;
        border-radius: 14px;
        border: 1px solid {border};
        margin: 15px 0;
    }}

    .question-number {{
        color: {accent_light} !important;
        font-weight: bold;
        font-size: 13px;
        letter-spacing: 1px;
    }}

    .question-card h3 {{
        color: {text} !important;
        font-size: 19px;
    }}

    /* Radio options */
    .stRadio label {{
        color: {text} !important;
    }}

    /* Result card */
    .result-card {{
        background: {result_bg};
        padding: 28px;
        border-radius: 18px;
        border: 1px solid {border};
        text-align: center;
        margin: 20px 0;
    }}

    .result-score {{
        font-size: 45px;
        font-weight: bold;
        color: {accent_light} !important;
    }}

    .result-label {{
        color: {muted} !important;
        font-size: 16px;
    }}

    /* Metrics */
    [data-testid="stMetric"] {{
        background-color: {card};
        border: 1px solid {border};
        padding: 16px;
        border-radius: 12px;
    }}

    [data-testid="stMetricValue"],
    [data-testid="stMetricLabel"] {{
        color: {text} !important;
    }}

    /* Expanders */
    [data-testid="stExpander"] {{
        background-color: {card};
        border: 1px solid {border};
        border-radius: 12px;
    }}

    /* Footer */
    .footer {{
        text-align: center;
        color: {muted};
        padding: 25px;
        font-size: 13px;
    }}

    hr {{
        border-color: {border};
    }}

</style>
""", unsafe_allow_html=True)


# Hero Section
st.markdown("""
<div class="hero">
    <h1>🧠 Quizero AI</h1>
    <p>Your personal AI quiz generator.</p>
    <p>
        Create quizzes, test your knowledge, and improve your learning
        with the power of Artificial Intelligence.
    </p>
</div>
""", unsafe_allow_html=True)


# Quiz Generation Function
def generate_quiz(client, topic, num_questions, difficulty):

    prompt = f"""
    Create a {difficulty}-level multiple-choice quiz
    about the following topic:

    {topic}

    Generate exactly {num_questions} questions.

    Each question must have exactly four options.
    Only one option must be correct.

    Return a valid JSON object in this format:

    {{
        "questions": [
            {{
                "question": "Question text?",
                "options": [
                    "Option A",
                    "Option B",
                    "Option C",
                    "Option D"
                ],
                "answer": "Exact correct option",
                "explanation": "Explain why this answer is correct."
            }}
        ]
    }}
    """

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an educational quiz generator. "
                    "Return only valid JSON."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.7
    )

    data = json.loads(
        response.choices[0].message.content
    )

    questions = data.get("questions")

    if not isinstance(questions, list):
        raise ValueError("Invalid quiz format.")

    if len(questions) != num_questions:
        raise ValueError(
            "AI generated an incorrect number of questions."
        )

    for q in questions:

        if not all(
            key in q
            for key in [
                "question",
                "options",
                "answer",
                "explanation"
            ]
        ):
            raise ValueError(
                "A question is missing required fields."
            )

        if not isinstance(q["options"], list) or len(q["options"]) != 4:
            raise ValueError(
                "Each question must have four options."
            )

        if q["answer"] not in q["options"]:
            raise ValueError(
                "Correct answer does not match any option."
            )

    return data


# Quiz Creation Section
st.markdown(
    '<div class="section-heading">✨ Create Your Quiz</div>',
    unsafe_allow_html=True
)

st.caption(
    "Enter a topic or paste your study material to get started."
)


# Topic Input
topic = st.text_area(
    "📚 Topic or Study Material",
    placeholder=(
        "Example: Python Programming, Database Management System, "
        "Artificial Intelligence..."
    ),
    height=130,
    key="topic_input"
)


# Quiz Settings
col1, col2 = st.columns(2)

with col1:

    num_questions = st.slider(
        "Number of Questions",
        min_value=3,
        max_value=10,
        value=5
    )

with col2:

    difficulty = st.selectbox(
        "Difficulty Level",
        ["Easy", "Medium", "Hard"]
    )


# Generate Quiz Button
if st.button(
    "🚀 Generate My Quiz",
    type="primary",
    use_container_width=True
):

    if not api_key.strip():

        st.error(
            "Please enter your Groq API Key in Settings."
        )

    elif not topic.strip():

        st.warning(
            "Please enter a topic or study material."
        )

    else:

        try:

            with st.spinner(
                "✨ Quizero AI is preparing your quiz..."
            ):

                client = Groq(
                    api_key=api_key.strip()
                )

                quiz = generate_quiz(
                    client,
                    topic.strip(),
                    num_questions,
                    difficulty
                )

                st.session_state.quiz_data = quiz
                st.session_state.submitted = False
                st.session_state.user_answers = {}

            st.success(
                "Your quiz is ready!"
            )

        except Exception as e:

            st.session_state.quiz_data = None
            st.session_state.submitted = False
            st.session_state.user_answers = {}

            st.error(
                f"Error generating quiz: {e}"
            )


# Quiz Display
if st.session_state.quiz_data:

    st.divider()

    st.markdown("## 📝 Your Quiz")

    st.caption(
        "Select one correct answer for each question."
    )

    questions = st.session_state.quiz_data["questions"]

    with st.form("quiz_form"):

        selected_answers = {}

        for idx, q in enumerate(questions):

            st.markdown(
                f"""
                <div class="question-card">
                    <span class="question-number">
                        QUESTION {idx + 1} OF {len(questions)}
                    </span>
                    <h3>{q['question']}</h3>
                </div>
                """,
                unsafe_allow_html=True
            )

            selected_answers[idx] = st.radio(
                f"Choose your answer for Question {idx + 1}:",
                q["options"],
                key=f"question_{idx}",
                index=None
            )

        submitted = st.form_submit_button(
            "✅ Submit My Answers",
            use_container_width=True
        )

        if submitted:

            if any(
                answer is None
                for answer in selected_answers.values()
            ):

                st.warning(
                    "Please answer all questions before submitting."
                )

            else:

                st.session_state.user_answers = selected_answers
                st.session_state.submitted = True


    # Results Section
    if st.session_state.submitted:

        st.divider()

        st.markdown("## 📊 Your Results")

        score = 0

        for idx, q in enumerate(questions):

            selected = st.session_state.user_answers[idx]
            correct = q["answer"]

            if selected == correct:
                score += 1

        percentage = (
            score / len(questions)
        ) * 100

        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">
                    YOUR FINAL SCORE
                </div>
                <div class="result-score">
                    {score}/{len(questions)}
                </div>
                <div class="result-label">
                    {percentage:.1f}% Accuracy
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.progress(
            percentage / 100
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Questions",
                len(questions)
            )

        with col2:
            st.metric(
                "Correct Answers",
                score
            )

        with col3:
            st.metric(
                "Incorrect Answers",
                len(questions) - score
            )

        if percentage >= 80:

            st.success(
                "🎉 Excellent performance! Keep it up!"
            )

        elif percentage >= 50:

            st.info(
                "👍 Good effort! Keep practicing."
            )

        else:

            st.warning(
                "💪 Keep learning. You can do better!"
            )

        st.divider()

        st.markdown("## 📖 Answer Review")

        for idx, q in enumerate(questions):

            selected = st.session_state.user_answers[idx]
            correct = q["answer"]

            with st.expander(
                f"Question {idx + 1}: {q['question']}"
            ):

                if selected == correct:

                    st.success(
                        f"Correct! Your answer: {selected}"
                    )

                else:

                    st.error(
                        f"Incorrect. Your answer: {selected}"
                    )

                    st.info(
                        f"Correct answer: {correct}"
                    )

                st.markdown("**💡 Explanation**")

                st.write(
                    q["explanation"]
                )

        st.divider()

        if st.button(
            "🔄 Create a New Quiz",
            use_container_width=True
        ):

            st.session_state.quiz_data = None
            st.session_state.submitted = False
            st.session_state.user_answers = {}

            st.rerun()


# Footer
st.markdown("""
<div class="footer">
    Made with ❤️ using Streamlit and Groq AI
    <br>
    © 2026 Quizero AI
</div>
""", unsafe_allow_html=True)
