import streamlit as st
import speech_recognition as sr
import tempfile
import os
from pydub import AudioSegment   # ✅ for MP3 → WAV
from streamlit_mic_recorder import mic_recorder

# Add FFmpeg to PATH
os.environ["PATH"] += os.pathsep + r"C:\ffmpeg\ffmpeg-8.0-full_build\bin"

# Initialize recognizer
recognizer = sr.Recognizer()

# ------------------ Audio Conversion ------------------
def convert_to_wav(input_path):
    """Convert any uploaded audio file to WAV format for SpeechRecognition."""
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

# ------------------ Braille Conversion ------------------
braille_dict = {
    "a": "⠁", "b": "⠃", "c": "⠉", "d": "⠙", "e": "⠑",
    "f": "⠋", "g": "⠛", "h": "⠓", "i": "⠊", "j": "⠚",
    "k": "⠅", "l": "⠇", "m": "⠍", "n": "⠝", "o": "⠕",
    "p": "⠏", "q": "⠟", "r": "⠗", "s": "⠎", "t": "⠞",
    "u": "⠥", "v": "⠧", "w": "⠺", "x": "⠭", "y": "⠽", "z": "⠵",
    " ": " ",
    "0": "⠚", "1": "⠁", "2": "⠃", "3": "⠉", "4": "⠙", "5": "⠑",
    "6": "⠋", "7": "⠛", "8": "⠓", "9": "⠊",
    ".": "⠲", ",": "⠂", "?": "⠦", "!": "⠖"
}

def text_to_braille(text: str) -> str:
    """Convert plain English text to Braille (Grade 1)."""
    return "".join(braille_dict.get(ch.lower(), ch) for ch in text)

# ------------------ Streamlit UI ------------------
st.set_page_config(page_title="Audio to Braille Converter", layout="centered")
st.title("🎙️ Audio to Braille Converter")
st.write("Upload or record audio → Speech Recognition → Braille Output")

# Option 1: Upload file
st.subheader("🔼 Upload Audio File")
uploaded_file = st.file_uploader("Upload an audio file", type=["wav", "mp3"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_path = tmp_file.name

    st.success("File uploaded successfully. Processing...")
    text_output = recognize_speech_from_file(tmp_path)
    st.text_area("Recognized Text:", text_output, height=150)

    if text_output and not text_output.startswith(("❌", "⚠️")):
        braille_output = text_to_braille(text_output)
        st.text_area("Braille Script:", braille_output, height=150)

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
    st.text_area("Recognized Text (from Mic):", text_output, height=150)

    if text_output and not text_output.startswith(("❌", "⚠️")):
        braille_output = text_to_braille(text_output)
        st.text_area("Braille Script (from Mic):", braille_output, height=150)

    os.remove(tmp_path)
