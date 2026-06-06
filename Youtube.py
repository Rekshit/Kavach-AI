import os
import re
import streamlit as st
from dotenv import load_dotenv
from google import genai
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable
)

# ---------------- LOAD ENV ----------------
load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

prompt = """
You are a YouTube video summarizer.
Summarize the transcript into clear bullet points within 250 words.
"""

# ---------------- VIDEO ID ----------------
def get_video_id(url):
    pattern = r'(?:v=|\/v\/|youtu\.be\/|\/embed\/|\/shorts\/|^)([A-Za-z0-9_-]{11})'
    match = re.search(pattern, url)
    return match.group(1) if match else None


# ---------------- TRANSCRIPT  ----------------
def extract_transcript_details(video_id):
    try:
        # Try default English / available transcript
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([t["text"] for t in transcript_list])

    except Exception:
        try:
            # Try ALL available transcripts (Hindi, auto, etc.)
            transcript_obj = YouTubeTranscriptApi.list_transcripts(video_id)

            for t in transcript_obj:
                transcript_list = t.fetch()
                return " ".join([i["text"] for i in transcript_list])

        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
            return None

        except Exception as e:
            return None


# ---------------- GEMINI ----------------
def generate_gemini_content(transcript_text):
    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt + transcript_text
        )
        return response.text

    except Exception as e:
        return f"Gemini Error: {str(e)}"


# ---------------- UI ----------------
st.set_page_config(page_title="YouTube AI Summarizer")
st.title("🎥 YouTube Transcript → AI Notes Generator")

youtube_link = st.text_input("Enter YouTube Video Link:")

# Thumbnail
if youtube_link:
    video_id = get_video_id(youtube_link)
    if video_id:
        st.image(
            f"https://img.youtube.com/vi/{video_id}/0.jpg",
            use_container_width=True
        )
    else:
        st.error("Invalid YouTube URL")


# ---------------- BUTTON ----------------
if st.button("Generate Notes"):
    video_id = get_video_id(youtube_link)

    if not video_id:
        st.warning("Please enter a valid YouTube link")
        st.stop()

    with st.spinner("Fetching transcript..."):
        transcript_text = extract_transcript_details(video_id)

    if not transcript_text:
        st.error("❌ Transcript not available for this video (YouTube restriction).")
        st.stop()

    with st.spinner("Generating AI summary..."):
        summary = generate_gemini_content(transcript_text)

    st.markdown("## 🧠 AI Generated Notes")
    st.write(summary)