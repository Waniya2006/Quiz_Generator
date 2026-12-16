# ✨ Quizero AI
Learn smarter. Test better.

An AI-powered multiple-choice quiz web app built with Streamlit and Groq, designed to help you practice any topic, test your knowledge, and learn from clear explanations.

✨ [Try the live app here](https://quizero-ai.streamlit.app/) ✨

## Purpose
Studying a topic and testing real recall are two different things. Quizero AI turns any subject or study area into a structured set of multiple-choice questions with instant scoring and detailed explanations so you can spot gaps and improve faster.

## What it does
You choose:
- The topic or study material you want to practice
- Your preferred difficulty level (`Easy`, `Medium`, or `Hard`)
- The number of MCQs (`3` to `50` questions, generated in batches)

It then generates a custom quiz where you can:
- Answer questions in an interactive quiz interface
- View your percentage score, total/correct/incorrect counts, and performance feedback
- Review every question with your selected answer, the right answer, and an explanation
- Switch between **Dark** and **Light** themes at any time

Questions and explanations are AI-generated, so please review tricky answers and verify key details against your study material.

## What it's made of

| Tool | Role |
| --- | --- |
| Python | Programming language |
| Streamlit | Web interface and deployment |
| Groq API | Runs the AI model |
| `openai/gpt-oss-120b` | Generates questions, options, correct answers, and explanations |
| Custom CSS | 3D depth styling, cards, buttons, and Dark/Light themes |

| File | Contents |
| --- | --- |
| `quiz_app.py` | Main Streamlit application code, UI styling, quiz generation, and grading logic |
| `requirements.txt` | Python dependencies required to run the app |

## How to Run Locally
1. Install Python (`3.10` or newer). On Windows, check **Add Python to PATH** during installation.
2. On this GitHub page, click the green **Code** button, select **Download ZIP**, and unzip the folder.
3. Open a terminal in the unzipped folder. On Windows, open the folder, type `cmd` in the address bar, and press **Enter**. On a Mac, open **Terminal**, type `cd ` (with a space), drag the folder into the window, and press **Enter**.
4. Install the required libraries:
   ```bash
   python -m pip install -r requirements.txt
