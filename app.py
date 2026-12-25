import json
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from query_parser import is_valid_news_query, extract_search_query
from news_scraper import get_news
from summarizer import summarize_news

# Optional voice imports
try:
    import pyttsx3
    import sounddevice as sd
    from vosk import Model, KaldiRecognizer
except ImportError:
    pyttsx3 = None
    sd = None
    Model = None
    KaldiRecognizer = None

# App configuration
st.set_page_config(
    page_title="PulseAI: Real-Time Company News Chatbot",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="auto",
)

st.markdown("# 🧠 PulseAI: Real-Time Company News Chatbot")
st.markdown(
    "Ask for the **latest company news**, for example:<br>"
    "- <span style='color:#1976d2;'>Get me the latest news about Amazon</span><br>"
    "- <span style='color:#1976d2;'>Tell me what happened to Nvidia yesterday</span><br>",
    unsafe_allow_html=True,
)

# Voice chat toggle
voice_chat = st.toggle("🎤 Voice Chat", value=False)
vosk_model_path = os.getenv("VOSK_MODEL_PATH", "models/vosk-model-small-en-us-0.15")

user_query = ""
if voice_chat:
    if not (Model and sd and KaldiRecognizer):
        st.warning(
            "Voice dependencies (`vosk`, `sounddevice`) are not installed. "
            "Install them to use microphone input, or type your query below."
        )
    elif not os.path.exists(vosk_model_path):
        st.warning(
            f"Vosk speech model not found at `{vosk_model_path}`. "
            "Download a Vosk model and set `VOSK_MODEL_PATH` in `.env`, or type your query below."
        )
    else:
        st.info("Voice chat is ON. Click 'Start Recording' and speak your query.")
        if "vosk_model" not in st.session_state:
            st.session_state["vosk_model"] = Model(vosk_model_path)
        if st.button("Start Recording"):
            import numpy as np

            st.write("Listening...")
            duration = 5
            fs = 16000
            rec = KaldiRecognizer(st.session_state["vosk_model"], fs)
            audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype="int16")
            sd.wait()
            rms = np.sqrt(np.mean(audio.astype(np.float32) ** 2))
            db = 20 * np.log10(rms + 1e-6)
            st.progress(min(max(int((db + 60) * 100 / 60), 0), 100), text=f"Mic Level: {db:.1f} dB")
            rec.AcceptWaveform(audio.tobytes())
            result = json.loads(rec.Result())
            user_query = result.get("text", "")
            st.write(f"You said: {user_query}")
            if not user_query:
                st.warning("No speech detected. Please try again and speak clearly into the microphone.")
            else:
                st.session_state["auto_get_news"] = True

if not user_query:
    user_query = st.text_input("Enter your Query:")

output_style = st.selectbox(
    "Choose Output Style",
    ["Formal business summary", "Casual conversation", "Quick bullet points"],
)


def _read_and_cleanup(item):
    text = item.get("text", "")
    path = item.get("file")
    if not text and path and os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception:
            text = ""
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass
    return text


# Auto-trigger Get News if flag is set (for voice)
if st.session_state.get("auto_get_news") or st.button("🔍 Get News"):
    st.session_state["auto_get_news"] = False
    if not user_query:
        st.warning("⚠️ Please enter a query.")
    elif not is_valid_news_query(user_query):
        greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
        small_talk = [
            ("how are you", "😊 I'm doing well, thank you! How can I help you with the latest company news today?"),
            ("how do you do", "😊 I'm doing great! How can I assist you with company news today?"),
            ("what's up", "Not much! Ready to get you the latest company news. What are you interested in?"),
            ("thank you", "You're welcome! If you need more news, just ask."),
            ("thanks", "You're welcome! Let me know if you need more news."),
        ]
        user_lower = user_query.lower().strip()
        if any(greet == user_lower or user_lower.startswith(greet + " ") for greet in greetings):
            st.success("👋 Hello! How can I help you with the latest company news today?")
        elif any(phrase in user_lower for phrase, _ in small_talk):
            for phrase, reply in small_talk:
                if phrase in user_lower:
                    st.info(reply)
                    break
        else:
            st.info("🤖 I'm your Company News Bot! Ask me for the latest news about any company, or just say hi.")
    else:
        if "," in user_query:
            company_names = [c.strip().title() for c in user_query.split(",") if c.strip()][:5]
        else:
            company_name = extract_search_query(user_query)
            if not company_name:
                st.error("❌ Please include a company name (for example: 'latest news about Microsoft').")
                st.stop()
            company_names = [company_name]

        for search_term in company_names:
            st.info(f"🔎 Searching for news about: **{search_term}**")
            news_items = get_news(search_term)
            if not news_items:
                st.warning(f"❌ No relevant news found for {search_term}. Try a different company or phrasing.")
                continue
            st.subheader(f"📰 News Sources Found: {search_term}")
            for item in news_items:
                st.markdown(f"- 🔗 [{item['title']}]({item['link']})")

            specific_keywords = [
                "ceo", "incident", "issue", "scandal", "lawsuit", "breach",
                "hack", "data leak", "fired", "resigned", "death", "accident",
                "arrest", "investigation",
            ]
            query_lower = user_query.lower()
            is_specific = any(word in query_lower for word in specific_keywords)

            if is_specific:
                combined_text = "\n\n".join(_read_and_cleanup(item) for item in news_items)
                articles_for_summary = [{
                    "title": f"Combined summary for: {search_term}",
                    "link": "",
                    "text": combined_text,
                }]
                st.subheader(f"✍️ AI-Powered Combined Summary: {search_term}")
                summary = summarize_news(articles_for_summary, style=output_style)
                st.success(summary)
            else:
                st.subheader(f"✍️ AI-Powered Summaries (Per Article): {search_term}")
                for item in news_items:
                    article_text = _read_and_cleanup(item)
                    if article_text:
                        summary = summarize_news(
                            [{"title": item["title"], "link": item["link"], "text": article_text}],
                            style=output_style,
                        )
                        st.info(f"**Summary:** {summary}")
                    else:
                        st.info("No article content available for summarization.")

    if voice_chat and pyttsx3:
        try:
            engine = pyttsx3.init()
            if "summary" in locals():
                engine.say(summary)
            elif "reply" in locals():
                engine.say(reply)
            engine.runAndWait()
        except Exception:
            pass
