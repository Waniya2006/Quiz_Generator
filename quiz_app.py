import json
import os
from dotenv import load_dotenv
from groq import Groq
import streamlit as st

# Load environment variables from .env if present
load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"

st.set_page_config(page_title="AI Quiz Generator", page_icon="🧠", layout="centered")
st.title("🧠 AI Quiz Generator")
st.caption(f"Powered by Groq (`{MODEL_NAME}`)")

# Sidebar for API Key
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.getenv("GROQ_API_KEY", ""),
        help="Get a free API key at https://console.groq.com/keys",
    )
    st.text_input("Model", value=MODEL_NAME, disabled=True)
    st.markdown("[Get a free Groq API Key →](https://console.groq.com/keys)")

# Initialize Session State
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None
if "submitted" not in st.session_state:
    st.session_state.submitted = False

# Quiz Configuration
topic = st.text_input(
    "Enter a Topic or Paste Study Text:",
    placeholder="e.g., Python Programming, World War II, Photosynthesis...",
)

col1, col2 = st.columns(2)
with col1:
    num_questions = st.slider("Number of Questions", min_value=3, max_value=10, value=5)
with col2:
    difficulty = st.selectbox("Difficulty Level", ["Easy", "Medium", "Hard"])


def generate_quiz(client: Groq, topic: str, num_questions: int, difficulty: str) -> dict:
    prompt = f"""
    Create a {difficulty}-level multiple-choice quiz about "{topic}" with exactly {num_questions} questions.
    Return ONLY a valid JSON object with this exact structure:
    {{
        "questions": [
            {{
                "question": "Question text here?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "Exact string of the correct option",
                "explanation": "Brief explanation of why this answer is correct."
            }}
        ]
    }}
    """

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful teacher that outputs strictly valid JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.7,
    )
    return json.loads(response.choices[0].message.content)


# Generate Quiz Button
if st.button("🚀 Generate Quiz", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your Groq API Key in the sidebar.")
    elif not topic.strip():
        st.warning("Please enter a topic or study text first.")
    else:
        with st.spinner("Generating your quiz..."):
            try:
                client = Groq(api_key=api_key)
                st.session_state.quiz_data = generate_quiz(
                    client, topic.strip(), num_questions, difficulty
                )
                st.session_state.submitted = False
            except Exception as e:
                st.error(f"Error generating quiz: {e}")

# Render Interactive Quiz
if st.session_state.quiz_data:
    st.divider()
    questions = st.session_state.quiz_data.get("questions", [])

    with st.form("quiz_form"):
        user_answers = {}
        for idx, q in enumerate(questions):
            st.subheader(f"Q{idx + 1}. {q['question']}")
            user_answers[idx] = st.radio(
                "Choose an answer:",
                options=q["options"],
                key=f"q_{idx}",
                index=None,
                label_visibility="collapsed",
            )
            st.write("")

        submit_btn = st.form_submit_button("✅ Submit Answers", use_container_width=True)
        if submit_btn:
            st.session_state.submitted = True

    # Show Score and Explanations
    if st.session_state.submitted:
        score = 0
        st.divider()
        st.header("📊 Results")

        for idx, q in enumerate(questions):
            selected = user_answers.get(idx)
            correct = q["answer"]

            if selected == correct:
                score += 1
                st.success(f"**Q{idx + 1}: Correct!** ({correct})")
            else:
                st.error(
                    f"**Q{idx + 1}: Incorrect.** You chose: `{selected}` | Correct answer: **{correct}**"
                )

            st.info(f"💡 **Explanation:** {q.get('explanation', '')}")

        st.metric(label="Final Score", value=f"{score} / {len(questions)}")