import os
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="AI Quiz & Summarizer",
    page_icon="📝",
    layout="centered",
)

st.title("📝 AI Quiz & Summarizer")
st.caption("Apne notes ya text paste karein — instant summary aur practice quiz tayyar!")

api_key = None
try:
    api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()

with st.sidebar:
    st.header("⚙️ Settings")

    if not api_key:
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Groq Console se hasil ki gayi API key paste karein.",
        ).strip()

    model_name = st.selectbox(
        "Model Select Karein",
        options=[
            "openai/gpt-oss-20b",
            "allam-2-7b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
        ],
        index=0,
    )

    mode = st.radio(
        "Output Mode",
        options=["Both (Summary + Quiz)", "Summary Only", "Quiz Only"],
        index=0,
    )

    difficulty = st.selectbox(
        "Quiz Difficulty",
        options=["Easy", "Medium", "Hard"],
        index=1,
    )

    num_questions = st.slider(
        "Number of Questions",
        min_value=3,
        max_value=15,
        value=5,
    )

source_text = st.text_area(
    "Notes / Text / Topic Content Paste Karein:",
    height=220,
    placeholder="Yahan apna lecture paragraph, article, ya study notes paste karein...",
)


def generate_output(text: str, selected_mode: str, q_count: int, diff: str, model: str, key: str) -> str:
    client = Groq(api_key=key)

    if selected_mode == "Summary Only":
        instruction = """
Create a clear, well-structured summary of the provided material:
1. **Short Overview** (3-4 lines)
2. **Key Bullet Points**
3. **Important Terms / Concepts** (if applicable)
"""
    elif selected_mode == "Quiz Only":
        instruction = f"""
Create {q_count} practice quiz questions at **{diff}** difficulty level strictly based on the provided material.
- Include Multiple Choice Questions (4 options: A, B, C, D) and short conceptual questions.
- Put a separate **"Answer Key & Brief Explanations"** section at the very end so the user can test themselves first.
"""
    else:
        instruction = f"""
Generate both a summary and a practice quiz based strictly on the provided material:

### PART 1: SUMMARY
- **Short Overview**
- **Key Bullet Points**
- **Core Takeaways**

### PART 2: PRACTICE QUIZ ({q_count} Questions — {diff} Level)
- Write {q_count} clear questions (mostly MCQs with options A, B, C, D).
- Add a separate **"Answer Key & Brief Explanations"** section at the bottom.
"""

    system_prompt = """
You are an expert academic tutor, summarizer, and quiz generator.
Be accurate, structured, and easy to read.
Reply in the same language as the input material (English or Roman Urdu/Urdu).
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"{instruction}\n\n---\nSOURCE MATERIAL:\n{text}"},
        ],
        temperature=0.5,
        max_tokens=1800,
    )
    return response.choices[0].message.content


if st.button("🚀 Generate", type="primary", use_container_width=True):
    if not api_key:
        st.error("⚠️ Groq API Key missing hai! Streamlit Secrets mein `GROQ_API_KEY` add karein ya left sidebar mein paste karein.")
    elif not source_text.strip():
        st.warning("⚠️ Pehle koi text ya notes paste karein.")
    else:
        with st.spinner("Summary aur Quiz tayyar ho raha hai..."):
            try:
                result = generate_output(
                    text=source_text.strip(),
                    selected_mode=mode,
                    q_count=num_questions,
                    diff=difficulty,
                    model=model_name,
                    key=api_key,
                )
                st.divider()
                st.markdown(result)
                st.download_button(
                    label="📥 Download Result (.md)",
                    data=result,
                    file_name="ai_quiz_summary.md",
                    mime="text/markdown",
                )
            except Exception as e:
                st.error(f"❌ API Error: {str(e)}")
