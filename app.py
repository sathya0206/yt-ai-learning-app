import streamlit as st
import json
import re
import os
from youtube_transcript_api import YouTubeTranscriptApi
from openai import OpenAI
from dotenv import load_dotenv

# --- OpenAI API Key from environment variable ---
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Set this variable securely for deployment!
client = OpenAI(api_key=OPENAI_API_KEY)

st.set_page_config(page_title="AI YouTube Learning Assistant", layout="wide")

def extract_video_id(youtube_url):
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11})',
        r'(?:embed\/)([0-9A-Za-z_-]{11})',
        r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})'
    ]
    for pattern in patterns:
        match = re.search(pattern, youtube_url)
        if match:
            return match.group(1)
    return None

def get_youtube_transcript(video_id):
    try:
        transcript_obj = YouTubeTranscriptApi()
        transcript = transcript_obj.fetch(video_id)
        full_text = ' '.join([snippet.text for snippet in transcript])
        return full_text
    except Exception as e:
        st.error(f"Error fetching transcript: {e}")
        return None

def generate_summary(transcript, language):
    if language == "Tamil":
        prompt = f"Summarize the following YouTube transcript in clear and concise Tamil, focusing on the key concepts taught:\n\n{transcript[:4000]}"
    else:
        prompt = f"Summarize the following YouTube transcript in clear and concise English, focusing on the key concepts taught:\n\n{transcript[:4000]}"
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": f"You are an expert assistant specialized in summarizing transcripts in {language}."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=700,
        temperature=0.3,
    )
    return response.choices[0].message.content.strip()

def generate_quiz(transcript, language):
    if language == "Tamil":
        prompt = (f"Create 5 multiple choice questions with 4 options each in Tamil, based only on the technical or educational content taught in the transcript below. "
                  "Do NOT create any questions about the author, advertisements, introductions, or unrelated chatter. "
                  "The questions should test understanding of the key concepts explained in the video. "
                  "Return ONLY a valid JSON array with keys: question (in Tamil), options (list in Tamil), correct (index), and explanation (in Tamil).\n\n"
                  f"Transcript:\n{transcript[:3000]}")
    else:
        prompt = (f"Create 5 multiple choice questions with 4 options each in English, based only on the technical or educational content taught in the transcript below. "
                  "Do NOT create any questions about the author, advertisements, introductions, or unrelated chatter. "
                  "The questions should test understanding of the key concepts explained in the video. "
                  "Return ONLY a valid JSON array with keys: question, options (list), correct (index), and explanation.\n\n"
                  f"Transcript:\n{transcript[:3000]}")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": f"You are an educational content AI that prepares quizzes in {language}."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=900,
        temperature=0.4,
    )
    raw_text = response.choices[0].message.content.strip()

    # Extract JSON array from possible surrounding text
    start_idx = raw_text.find('[')
    end_idx = raw_text.rfind(']') + 1

    if start_idx == -1 or end_idx == -1:
        st.error("No JSON array found in the AI response.")
        return []

    json_text = raw_text[start_idx:end_idx]

    try:
        quiz_data = json.loads(json_text)
        return quiz_data
    except json.JSONDecodeError as e:
        st.error(f"JSON decode error: {e}")
        st.text_area("Raw Quiz Response", raw_text, height=300)
        return []

# --- Session State Initialization ---
if 'transcript' not in st.session_state:
    st.session_state.transcript = None
if 'summary' not in st.session_state:
    st.session_state.summary = None
if 'quiz' not in st.session_state:
    st.session_state.quiz = None
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = False
if 'video_id' not in st.session_state:
    st.session_state.video_id = None
if 'language' not in st.session_state:
    st.session_state.language = "English"

# --- UI ---
st.title("🎥 AI YouTube Learning Assistant")
st.markdown("Enter a YouTube URL (English videos only) to get the transcript, summary, and quiz. Choose Tamil for quiz/summary in Tamil.")

language = st.selectbox("Select Language", ["English", "Tamil"])
st.session_state.language = language

youtube_url = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...")

if st.button("Process Video"):
    if not youtube_url:
        st.warning("Please enter a valid YouTube URL.")
    else:
        video_id = extract_video_id(youtube_url)
        if not video_id:
            st.error("Could not parse video ID from the URL.")
        else:
            # Reset state for new video
            if video_id != st.session_state.video_id or language != st.session_state.language:
                st.session_state.transcript = None
                st.session_state.summary = None
                st.session_state.quiz = None
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.video_id = video_id
                st.session_state.language = language

            with st.spinner("Fetching transcript..."):
                transcript = get_youtube_transcript(video_id)
            if transcript:
                st.session_state.transcript = transcript

                with st.spinner("Generating summary..."):
                    summary = generate_summary(transcript, language)
                st.session_state.summary = summary

                with st.spinner("Generating quiz questions..."):
                    quiz = generate_quiz(transcript, language)
                st.session_state.quiz = quiz
            else:
                st.error("Transcript could not be retrieved for this video.")

# --- Display summary ---
if st.session_state.summary:
    st.subheader("📝 Summary")
    st.write(st.session_state.summary)

# --- Display and handle quiz ---
quiz = st.session_state.quiz
if quiz:
    st.subheader("🧠 Quiz")

    # Initialize quiz answers if not present or quiz length changed
    if not st.session_state.quiz_answers or len(st.session_state.quiz_answers) != len(quiz):
        st.session_state.quiz_answers = {i: "-- Select an answer --" for i in range(len(quiz))}
        st.session_state.quiz_submitted = False

    for idx, q in enumerate(quiz):
        st.markdown(f"**Q{idx+1}:** {q['question']}")
        options = ["-- Select an answer --"] + q['options']
        current_answer = st.session_state.quiz_answers.get(idx, "-- Select an answer --")
        try:
            selected_index = options.index(current_answer)
        except ValueError:
            selected_index = 0

        selected_option = st.radio(
            f"Choose your answer for Q{idx+1}:",
            options=options,
            key=f"quiz_q_{idx}",
            index=selected_index
        )
        st.session_state.quiz_answers[idx] = selected_option

    if st.button("Submit Quiz"):
        st.session_state.quiz_submitted = True

    if st.session_state.quiz_submitted:
        total = len(quiz)
        score = 0
        all_answered = True

        for idx, q in enumerate(quiz):
            user_ans = st.session_state.quiz_answers.get(idx, "-- Select an answer --")
            correct_ans = q['options'][q['correct']]

            if user_ans == "-- Select an answer --":
                all_answered = False
                st.warning(f"Please select an answer for question {idx+1}.")
                continue

            if user_ans == correct_ans:
                score += 1
                st.success(f"Q{idx+1}: Correct!")
            else:
                st.error(f"Q{idx+1}: Wrong! Correct answer is: {correct_ans}")
                st.info(f"Explanation: {q['explanation']}")

        if all_answered:
            st.markdown(f"### Your Score: {score} / {total}  ({(score/total)*100:.1f}%)")
