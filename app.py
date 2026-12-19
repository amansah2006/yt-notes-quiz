import streamlit as st
from dotenv import load_dotenv
from src.transcript import fetch_transcript
from src.generator import generate_notes, generate_quiz, get_demo_data

load_dotenv()

st.set_page_config(page_title="YT Notes & Quiz Generator", page_icon="🎓", layout="wide")
st.title("🎓 YouTube Lecture Notes & Quiz Generator")

# Sidebar controls
with st.sidebar:
    st.header("Settings")
    demo_mode = st.toggle("Demo Mode (No API Key)", value=False)
    api_key_input = st.text_input("Gemini API Key (optional if in .env)", type="password")
    language = st.selectbox("Output Language", ["English", "Hinglish", "Hindi"])
    num_questions = st.slider("Number of Quiz Questions", 3, 10, 5)
    difficulty = st.selectbox("Quiz Difficulty", ["Easy", "Medium", "Hard"], index=1)

url = st.text_input("Paste YouTube Lecture URL", placeholder="https://www.youtube.com/watch?v=...")

if st.button("Generate Notes & Quiz", type="primary"):
    if demo_mode:
        transcript, notes, quiz = get_demo_data()
        st.session_state["transcript"] = transcript
        st.session_state["notes"] = notes
        st.session_state["quiz"] = quiz
        st.session_state["submitted"] = False
        st.success("Demo data loaded!")
    elif not url.strip():
        st.warning("Pehle ek YouTube URL paste karo.")
    else:
        try:
            with st.spinner("Transcript fetch ho raha hai..."):
                transcript = fetch_transcript(url)
            with st.spinner("Gemini se notes aur quiz ban rahe hain..."):
                notes = generate_notes(transcript, language=language, api_key=api_key_input or None)
                quiz = generate_quiz(
                    transcript,
                    num_questions=num_questions,
                    difficulty=difficulty,
                    language=language,
                    api_key=api_key_input or None,
                )
            st.session_state["transcript"] = transcript
            st.session_state["notes"] = notes
            st.session_state["quiz"] = quiz
            st.session_state["submitted"] = False
            st.success("Done! Neeche tabs mein check karo.")
        except Exception as e:
            st.error(f"Error: {e}")

# Display Results
if "notes" in st.session_state and "quiz" in st.session_state:
    tab1, tab2, tab3 = st.tabs(["📝 Structured Notes", "🧠 Interactive Quiz", "📄 Raw Transcript"])

    with tab1:
        st.markdown(st.session_state["notes"])
        st.download_button(
            label="⬇️ Download Notes (.md)",
            data=st.session_state["notes"],
            file_name="lecture_notes.md",
            mime="text/markdown",
        )

    with tab2:
        quiz = st.session_state["quiz"]
        user_answers = {}

        for idx, q in enumerate(quiz.questions):
            st.subheader(f"Q{idx + 1}. {q.question}")
            user_answers[idx] = st.radio(
                "Choose an option:",
                q.options,
                key=f"q_{idx}",
                index=None,
            )

        if st.button("Submit Quiz"):
            st.session_state["submitted"] = True

        if st.session_state.get("submitted"):
            score = 0
            st.divider()
            for idx, q in enumerate(quiz.questions):
                selected = user_answers.get(idx)
                if selected == q.correct_answer:
                    score += 1
                    st.success(f"Q{idx + 1}: Correct! ✅ — {q.explanation}")
                else:
                    st.error(
                        f"Q{idx + 1}: Wrong ❌ | Correct: **{q.correct_answer}** — {q.explanation}"
                    )
            st.info(f"### Final Score: {score} / {len(quiz.questions)}")

    with tab3:
        st.text_area("Transcript", st.session_state["transcript"], height=350)
