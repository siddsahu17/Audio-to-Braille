import streamlit as st
import speech_recognition as sr
import tempfile
import os
from pydub import AudioSegment   # ✅ for MP3 → WAV
from streamlit_mic_recorder import mic_recorder

os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\ffmpeg-8.0-full_build\bin"

# Initialize recognizer
recognizer = sr.Recognizer()

from pydub import AudioSegment
import os

def convert_to_wav(input_path):
    """
    Convert any uploaded audio file to WAV format for SpeechRecognition.
    """
    # Use ffmpeg auto-detection (works for mp3, m4a, webm, wav etc.)
    try:
        sound = AudioSegment.from_file(input_path)  
    except Exception as e:
        raise RuntimeError(f"Could not decode audio file: {e}")

    wav_path = os.path.splitext(input_path)[0] + ".wav"
    sound.export(wav_path, format="wav")
    return wav_path


def recognize_speech_from_file(audio_file_path):
    """Recognize speech from audio file"""
    wav_path = convert_to_wav(audio_file_path)  # ensure WAV
    with sr.AudioFile(wav_path) as source:
        audio = recognizer.record(source)
    try:
        text = recognizer.recognize_google(audio, language="en-IN")
        return text
    except sr.UnknownValueError:
        return "❌ Could not understand the audio."
    except sr.RequestError as e:
        return f"⚠️ Recognition error: {e}"

# ------------------ Streamlit UI ------------------
st.set_page_config(page_title="Audio to Text Converter", layout="centered")
st.title("🎙️ Vernacular Audio to Text Converter")
st.write("Upload an **MP3/WAV** file or record from mic to convert speech into text.")

# Option 1: Upload file
st.subheader("🔼 Upload Audio File")
uploaded_file = st.file_uploader("Upload an audio file", type=["wav", "mp3"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_path = tmp_file.name

    st.success("File uploaded successfully. Processing...")
    text_output = recognize_speech_from_file(tmp_path)
    st.text_area("Recognized Text:", text_output, height=200)
    os.remove(tmp_path)

# Option 2: Mic recording
st.subheader("🎤 Record from Microphone")
audio = mic_recorder(start_prompt="🎙️ Start Recording", stop_prompt="🛑 Stop Recording", key="recorder")

if audio:
    st.success("Recording captured. Processing...")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_file.write(audio["bytes"])
        tmp_path = tmp_file.name

    text_output = recognize_speech_from_file(tmp_path)
    st.text_area("Recognized Text (from Mic):", text_output, height=200)
    os.remove(tmp_path)
