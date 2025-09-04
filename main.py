import streamlit as st
import tempfile
import os
from pydub import AudioSegment
from streamlit_mic_recorder import mic_recorder
import whisper

# Load Whisper model (tiny, base, small, medium, large)
@st.cache_resource
def load_model():
    return whisper.load_model("base")   # you can use "small" or "medium" for better accuracy

model = load_model()

# Ensure ffmpeg in PATH
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\ffmpeg-8.0-full_build\bin"

# Convert to WAV for safety (optional, Whisper accepts mp3 too)
def convert_to_wav(input_path):
    try:
        sound = AudioSegment.from_file(input_path)  
    except Exception as e:
        raise RuntimeError(f"Could not decode audio file: {e}")
    wav_path = os.path.splitext(input_path)[0] + ".wav"
    sound.export(wav_path, format="wav")
    return wav_path

def transcribe_with_whisper(audio_path):
    # Directly transcribe using Whisper
    result = model.transcribe(audio_path, language="en")
    return result["text"]

# ------------------ Streamlit UI ------------------
st.set_page_config(page_title="Whisper AI - Audio to Text", layout="centered")
st.title("🎙️ Whisper AI - Vernacular Audio to Text Converter")
st.write("Upload an **MP3/WAV** file or record from mic to convert speech into text using Whisper AI.")

# Option 1: Upload file
st.subheader("🔼 Upload Audio File")
uploaded_file = st.file_uploader("Upload an audio file", type=["wav", "mp3", "m4a", "webm"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_path = tmp_file.name

    st.success("File uploaded successfully. Processing with Whisper...")
    text_output = transcribe_with_whisper(tmp_path)
    st.text_area("Recognized Text:", text_output, height=200)
    os.remove(tmp_path)

# Option 2: Mic recording
st.subheader("🎤 Record from Microphone")
audio = mic_recorder(start_prompt="🎙️ Start Recording", stop_prompt="🛑 Stop Recording", key="recorder")

if audio:
    st.success("Recording captured. Processing with Whisper...")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_file.write(audio["bytes"])
        tmp_path = tmp_file.name

    text_output = transcribe_with_whisper(tmp_path)
    st.text_area("Recognized Text (from Mic):", text_output, height=200)
    os.remove(tmp_path)
