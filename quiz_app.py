import os
import json
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Quizero AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- SESSION STATE ----------------

if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}

# ---------------- API KEY ----------------

def get_api_key():
    """Read API key from Streamlit Secrets, then environment."""

    try:
        api_key = st.secrets.get("GROQ_API_KEY", "")
        if api_key:
            return api_key.strip()
    except Exception:
        pass

    return os.getenv("GROQ_API_KEY", "").strip()


# ---------------- THEME ----------------

if st.session_state.theme == "Dark":
    colors = {
        "background": "#0B1020",
        "sidebar": "#11182A",
        "card": "#151D32",
        "text": "#F1F5F9",
        "muted": "#A8B3C7",
        "border": "#293653",
        "accent": "#8B6CEF",
        "input": "#151D32",
        "result": "linear-gradient(135deg, #30245B, #172554)"
    }
else:
    colors = {
        "background": "#F5F3FF",
        "sidebar": "#FFFFFF",
        "card": "#FFFFFF",
        "text": "#241B3B",
        "muted": "#64748B",
        "border": "#E2D9F3",
        "accent": "#7656D8",
        "input": "#FFFFFF",
        "result": "linear-gradient(135deg, #EDE9FE, #DBEAFE)"
    }

# ---------------- CUSTOM CSS ----------------

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {colors["background"]};
        color: {colors["text"]};
    }}

    [data-testid="stSidebar"] {{
        background-color: {colors["sidebar"]};
        border-right: 1px solid {colors["border"]};
    }}

    [data-testid="stSidebar"] * {{
        color: {colors["text"]};
    }}

    h1, h2, h3, h4, p, label {{
        color: {colors["text"]};
    }}

    .hero {{
        text-align: center;
        padding: 28px 15px;
        border: 1px solid {colors["border"]};
        border-radius: 18px;
        background: {colors["card"]};
        margin-bottom: 25px;
    }}

    .hero-title {{
        font-size: 38px;
        font-weight: 800;
        color: {colors["accent"]};
        margin-bottom: 8px;
    }}

    .hero-subtitle {{
        color: {colors["muted"]};
        font-size: 16px;
    }}

    .section-card {{
        background: {colors["card"]};
        border: 1px solid {colors["border"]};
        border-radius: 14px;
        padding: 18px;
        margin: 15px 0;
    }}

    .question-card {{
        background: {colors["card"]};
        border: 1px solid {colors["border"]};
        border-radius: 14px;
        padding: 18px;
        margin: 15px 0;
    }}

    .result-card {{
        background: {colors["result"]};
        border: 1px solid {colors["border"]};
        border-radius: 16px;
        padding: 25px;
        text-align: center;
        margin: 20px 0;
    }}

    .result-score {{
        font-size: 42px;
        font-weight: 800;
        color: {colors["accent"]};
    }}

    .stTextArea textarea,
    .stTextInput input {{
        background-color: {colors["input"]} !important;
        color: {colors["text"]} !important;
        border: 1px solid {colors["border"]} !important;
        border-radius: 10px !important;
    }}

    .stSelectbox div[data-baseweb="select"] > div {{
        background-color: {colors["input"]};
        color: {colors["text"]};
        border-color: {colors["border"]};
    }}

    .stRadio label {{
        color: {colors["text"]} !important;
    }}

    .stButton > button {{
        background-color: {colors["accent"]};
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 22px;
        font-weight: 600;
        width: 100%;
    }}

    .stButton > button:hover {{
        opacity: 0.88;
        color: white;
        border: none;
    }}

    [data-testid="stMetric"] {{
        background: {colors["card"]};
        border: 1px solid {colors["border"]};
        border-radius: 12px;
        padding: 15px;
    }}

    hr {{
        border-color: {colors["border"]};
    }}

    .footer {{
        text-align: center;
        color: {colors["muted"]};
        padding: 25px 0 10px;
        font-size: 13px;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown(
        f"""
        <h2 style="color:{colors['accent']};">🧠 Quizero AI</h2>
        <p style="color:{colors['muted']};">
            Your AI-powered quiz generator
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("🎨 Appearance")

    st.radio(
        "Select Theme",
        ["Dark", "Light"],
        horizontal=True,
        key="theme"
    )

    st.divider()

    st.subheader("🤖 AI Model")
    st.write("Groq | openai/gpt-oss-120b")

    st.caption("API connection is managed securely by the app.")

    st.divider()

    st.subheader("✨ Features")
    st.write("• AI-generated MCQs")
    st.write("• Multiple difficulty levels")
    st.write("• Instant result and scoring")
    st.write("• Answer explanations")
    st.write("• Dark and Light themes")

# ---------------- HEADER ----------------

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">🧠 Quizero AI</div>
        <div class="hero-subtitle">
            Generate smart quizzes, test your knowledge
            and discover your score!
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------- QUIZ GENERATION ----------------

def generate_quiz(topic, number_of_questions, difficulty):

    api_key = get_api_key()

    if not api_key:
        st.error(
            "API key is not configured. Please contact the app owner."
        )
        return None

    client = Groq(api_key=api_key)

    prompt = f"""
    Create exactly {number_of_questions} multiple-choice questions
    about: {topic}

    Difficulty: {difficulty}

    Requirements:
    1. Every question must have exactly four options.
    2. Each question must have only one correct answer.
    3. Include a clear explanation for every correct answer.
    4. Questions must match the selected difficulty.
    5. Return valid JSON only. Do not include Markdown fences.

    Use this exact JSON structure:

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
          "correct_answer": "Exact correct option text",
          "explanation": "Explanation of the correct answer"
        }}
      ]
    }}
    """

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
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
            temperature=0.7,
            max_tokens=5000
        )

        content = response.choices[0].message.content.strip()

        # Remove Markdown code fences if returned by the model
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0].strip()

        quiz_data = json.loads(content)

        questions = quiz_data.get("questions", [])

        if len(questions) != number_of_questions:
            st.error("AI returned an unexpected number of questions. Please try again.")
            return None

        for question in questions:
            if not all(
                key in question
                for key in [
                    "question",
                    "options",
                    "correct_answer",
                    "explanation"
                ]
            ):
                st.error("The generated quiz has an incomplete question. Please try again.")
                return None

            if len(question["options"]) != 4:
                st.error("A question does not have exactly four options. Please try again.")
                return None

            if question["correct_answer"] not in question["options"]:
                st.error("A correct answer is missing from the options. Please try again.")
                return None

        return quiz_data

    except json.JSONDecodeError:
        st.error("AI returned an invalid quiz format. Please try again.")
        return None

    except Exception as error:
        st.error(f"Quiz generation failed: {error}")
        return None


# ---------------- NEW QUIZ INPUTS ----------------

if st.session_state.quiz_data is None:

    st.subheader("📚 Create Your Quiz")
    st.write("Enter a topic and customize your quiz below.")

    topic = st.text_area(
        "📖 Topic or Study Material",
        placeholder=(
            "Example: Python Programming, Database Management System, "
            "Artificial Intelligence..."
        ),
        height=130,
        key="topic_input"
    )

    col1, col2 = st.columns(2)

    with col1:
        number_of_questions = st.slider(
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

    if st.button("🚀 Generate My Quiz", use_container_width=True):

        if not topic.strip():
            st.warning("Please enter a topic first.")

        else:
            with st.spinner("🤖 Quizero AI is creating your quiz..."):

                quiz = generate_quiz(
                    topic,
                    number_of_questions,
                    difficulty
                )

                if quiz:
                    st.session_state.quiz_data = quiz
                    st.session_state.submitted = False
                    st.session_state.user_answers = {}
                    st.rerun()


# ---------------- DISPLAY QUIZ ----------------

if st.session_state.quiz_data is not None:

    questions = st.session_state.quiz_data["questions"]

    st.subheader("📝 Your Quiz")
    st.caption(f"Total Questions: {len(questions)}")

    if not st.session_state.submitted:

        with st.form("quiz_form"):

            selected_answers = {}

            for index, question in enumerate(questions):

                st.markdown(
                    f"""
                    <div class="question-card">
                        <h4>Question {index + 1}</h4>
                        <p>{question["question"]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                selected_answers[index] = st.radio(
                    f"Choose your answer for Question {index + 1}",
                    question["options"],
                    index=None,
                    key=f"question_{index}"
                )

                st.divider()

            submitted = st.form_submit_button(
                "✅ Submit My Answers",
                use_container_width=True
            )

            if submitted:

                unanswered = [
                    index + 1
                    for index, answer in selected_answers.items()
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

    # ---------------- RESULTS ----------------

    if st.session_state.submitted:

        correct_count = 0

        for index, question in enumerate(questions):
            if (
                st.session_state.user_answers[index]
                == question["correct_answer"]
            ):
                correct_count += 1

        total_questions = len(questions)
        wrong_count = total_questions - correct_count
        percentage = (correct_count / total_questions) * 100

        st.subheader("🏆 Your Quiz Results")

        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-score">{percentage:.0f}%</div>
                <h3>Quiz Completed!</h3>
                <p>You scored {correct_count} out of {total_questions}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Questions", total_questions)
        col2.metric("Correct Answers", correct_count)
        col3.metric("Wrong Answers", wrong_count)

        st.progress(percentage / 100)

        if percentage == 100:
            st.success("Excellent! You answered every question correctly.")
        elif percentage >= 70:
            st.success("Great work! You have a good understanding of this topic.")
        elif percentage >= 40:
            st.info("Good effort! Keep practicing to improve your score.")
        else:
            st.warning("Keep learning and try another quiz. You can improve!")

        st.divider()

        st.subheader("📋 Answer Review")

        for index, question in enumerate(questions):

            user_answer = st.session_state.user_answers[index]
            correct_answer = question["correct_answer"]

            st.markdown(f"### Question {index + 1}")
            st.write(question["question"])

            if user_answer == correct_answer:
                st.success(f"Correct Answer: {user_answer}")
            else:
                st.error(f"Your Answer: {user_answer}")
                st.info(f"Correct Answer: {correct_answer}")

            st.write(f"**Explanation:** {question['explanation']}")
            st.divider()

        if st.button("🔄 Create a New Quiz", use_container_width=True):

            st.session_state.quiz_data = None
            st.session_state.submitted = False
            st.session_state.user_answers = {}

            st.rerun()


# ---------------- FOOTER ----------------

st.markdown(
    """
    <div class="footer">
        Made with ❤️ using Streamlit and Groq AI
        <br>
        © 2026 Quizero AI
    </div>
    """,
    unsafe_allow_html=True
)
