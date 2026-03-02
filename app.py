import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
import random

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(page_title="AI Study Buddy", layout="wide")
st.title("📚 AI Study Buddy")

# -----------------------------
# Session State
# -----------------------------
if "notes_text" not in st.session_state:
    st.session_state.notes_text = ""
if "flashcards" not in st.session_state:
    st.session_state.flashcards = []
if "quiz_cards" not in st.session_state:
    st.session_state.quiz_cards = []
if "quiz_generated" not in st.session_state:
    st.session_state.quiz_generated = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# -----------------------------
# PDF Upload
# -----------------------------
uploaded_file = st.file_uploader("Upload your PDF notes", type="pdf")

def extract_text_from_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

if uploaded_file:
    with st.spinner("Processing PDF..."):
        st.session_state.notes_text = extract_text_from_pdf(uploaded_file)
    st.success("Notes processed!")

# -----------------------------
# Groq Chat Wrapper
# -----------------------------
def generate_response(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a helpful study assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        max_tokens=1024
    )
    return response.choices[0].message.content

# -----------------------------
# Mode Selection
# -----------------------------
mode = st.sidebar.radio("Choose Mode", ["Flashcards", "Quiz", "Chat with Notes"])

# -----------------------------
# Flashcards
# -----------------------------
if mode == "Flashcards":
    if uploaded_file:
        if st.button("Generate Flashcards"):
            prompt = f"Generate 5 simple question:answer flashcards from these notes:\n{st.session_state.notes_text}"
            with st.spinner("Generating flashcards..."):
                result = generate_response(prompt)
                flashcards = []
                for line in result.split("\n"):
                    if ":" in line:
                        q, a = line.split(":", 1)
                        flashcards.append({"question": q.strip(), "answer": a.strip()})
                st.session_state.flashcards = flashcards
            st.success("Flashcards generated!")

        if st.session_state.flashcards:
            st.subheader("🃏 Flashcards")
            for idx, card in enumerate(st.session_state.flashcards):
                with st.expander(f"Flashcard {idx+1}: {card['question']}"):
                    st.write(card["answer"])
        else:
            st.info("Upload notes and click 'Generate Flashcards' to see them.")
    else:
        st.info("Upload a PDF first!")

# -----------------------------
# Quiz
# -----------------------------
elif mode == "Quiz":
    if uploaded_file:
        if st.button("Generate Quiz"):
            prompt = f"Generate 5 simple question:answer pairs from these notes:\n{st.session_state.notes_text}\nUse 'Question: ... Answer: ...' format."
            with st.spinner("Generating quiz..."):
                result = generate_response(prompt)
                quiz_cards = []
                for line in result.split("\n"):
                    line = line.strip()
                    if line.lower().startswith("question:") and "answer:" in line.lower():
                        parts = line.split("Answer:", 1)
                        question = parts[0].replace("Question:", "").strip()
                        answer = parts[1].strip()
                        quiz_cards.append({"question": question, "answer": answer})
                st.session_state.quiz_cards = quiz_cards
                st.session_state.quiz_generated = True

        # Render quiz immediately based on session state
        if st.session_state.quiz_generated and st.session_state.quiz_cards:
            st.subheader("📝 Quiz Time")
            cards = st.session_state.quiz_cards.copy()
            random.shuffle(cards)
            for idx, card in enumerate(cards):
                user_answer = st.text_input(
                    f"Q: {card['question']}",
                    key=f"quiz_{idx}"
                )
                if user_answer:
                    if user_answer.strip().lower() == card['answer'].strip().lower():
                        st.success("✅ Correct!")
                    else:
                        st.error(f"❌ Wrong! Answer: {card['answer']}")
        else:
            st.info("Click 'Generate Quiz' to create your quiz from the uploaded notes.")
    else:
        st.info("Upload a PDF first!")

# -----------------------------
# Chat with Notes
# -----------------------------
elif mode == "Chat with Notes":
    if uploaded_file:
        user_input = st.text_input("Ask me anything about your notes:", key="chat_input")
        if user_input:
            prompt = f"Based on these notes:\n{st.session_state.notes_text}\nAnswer the question: {user_input}"
            with st.spinner("Generating answer..."):
                answer = generate_response(prompt)
                st.session_state.chat_history.append({"question": user_input, "answer": answer})

        if st.session_state.chat_history:
            st.subheader("💬 Chat History")
            for chat in st.session_state.chat_history[::-1]:
                st.markdown(f"**Q:** {chat['question']}")
                st.markdown(f"**A:** {chat['answer']}")
    else:
        st.info("Upload a PDF first!")