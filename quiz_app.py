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
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="centered"
)

st.title("🧠 AI Quiz Generator")
st.caption(f"Powered by Groq | Model: {MODEL_NAME}")


# Session State
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False

if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}


# Sidebar Settings
with st.sidebar:
    st.header("⚙️ Settings")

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
        "[Get Groq API Key](https://console.groq.com/keys)"
    )


# Quiz Configuration
st.subheader("📝 Create Your Quiz")

topic = st.text_area(
    "Enter a Topic or Paste Study Text:",
    placeholder="Example: Python Programming, Artificial Intelligence...",
    height=120
)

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


# Generate Quiz Function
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

    # Validate quiz structure
    questions = data.get("questions")

    if not isinstance(questions, list):
        raise ValueError("Invalid quiz format.")

    if len(questions) != num_questions:
        raise ValueError("AI generated an incorrect number of questions.")

    for q in questions:
        if not all(
            key in q
            for key in ["question", "options", "answer", "explanation"]
        ):
            raise ValueError("A question is missing required fields.")

        if not isinstance(q["options"], list) or len(q["options"]) != 4:
            raise ValueError("Each question must have four options.")

        if q["answer"] not in q["options"]:
            raise ValueError("Correct answer does not match any option.")

    return data


# Generate Quiz Button
if st.button(
    "🚀 Generate Quiz",
    type="primary",
    use_container_width=True
):

    if not api_key.strip():
        st.error("Please enter your Groq API Key.")

    elif not topic.strip():
        st.warning("Please enter a topic or study text.")

    else:
        try:
            with st.spinner("Generating your quiz..."):

                client = Groq(api_key=api_key.strip())

                quiz = generate_quiz(
                    client,
                    topic.strip(),
                    num_questions,
                    difficulty
                )

                st.session_state.quiz_data = quiz
                st.session_state.submitted = False
                st.session_state.user_answers = {}

            st.success("Quiz generated successfully!")

        except Exception as e:
            st.session_state.quiz_data = None
            st.session_state.submitted = False
            st.session_state.user_answers = {}

            st.error(f"Error generating quiz: {e}")


# Display Quiz
if st.session_state.quiz_data:

    st.divider()
    st.subheader("📚 Your Quiz")

    questions = st.session_state.quiz_data["questions"]

    with st.form("quiz_form"):

        selected_answers = {}

        for idx, q in enumerate(questions):

            st.markdown(
                f"**Q{idx + 1}. {q['question']}**"
            )

            selected_answers[idx] = st.radio(
                "Choose your answer:",
                q["options"],
                key=f"question_{idx}",
                index=None
            )

            st.write("")

        submitted = st.form_submit_button(
            "✅ Submit Answers",
            use_container_width=True
        )

        if submitted:

            if any(answer is None for answer in selected_answers.values()):
                st.warning("Please answer all questions before submitting.")

            else:
                st.session_state.user_answers = selected_answers
                st.session_state.submitted = True


    # Results Section
    if st.session_state.submitted:

        st.divider()
        st.header("📊 Quiz Results")

        score = 0

        for idx, q in enumerate(questions):

            selected = st.session_state.user_answers[idx]
            correct = q["answer"]

            if selected == correct:

                score += 1

                st.success(
                    f"Q{idx + 1}: Correct! Your answer: {selected}"
                )

            else:

                st.error(
                    f"Q{idx + 1}: Incorrect. "
                    f"Your answer: {selected}"
                )

                st.write(
                    f"Correct answer: **{correct}**"
                )

            st.info(
                f"💡 Explanation: {q['explanation']}"
            )

        percentage = (score / len(questions)) * 100

        st.divider()

        st.metric(
            "Final Score",
            f"{score} / {len(questions)}"
        )

        st.progress(percentage / 100)

        st.write(
            f"**Your Percentage: {percentage:.1f}%**"
        )

        if percentage >= 80:
            st.success("Excellent performance! 🎉")

        elif percentage >= 50:
            st.info("Good effort! Keep practicing. 👍")

        else:
            st.warning("Keep learning and try again! 💪")

        if st.button("🔄 Create New Quiz"):
            st.session_state.quiz_data = None
            st.session_state.submitted = False
            st.session_state.user_answers = {}
            st.rerun()
