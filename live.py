import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, AudioProcessorBase
import whisper
import numpy as np
import av
import queue

# Load Whisper model once
@st.cache_resource
def load_model():
    return whisper.load_model("base")

model = load_model()

# Shared queue to push audio chunks
audio_queue = queue.Queue()

class AudioProcessor(AudioProcessorBase):
    def recv_audio(self, frame: av.AudioFrame) -> av.AudioFrame:
        # Convert audio frame to numpy
        audio = frame.to_ndarray()
        audio = audio.astype(np.float32) / 32768.0  # normalize to -1.0 to 1.0
        audio_queue.put(audio.flatten())
        return frame

# Live transcription function
def transcribe_stream():
    st.subheader("📝 Live Transcription")
    text_box = st.empty()
    transcript = ""

    buffer = np.array([], dtype=np.float32)

    while True:
        try:
            chunk = audio_queue.get(timeout=1)
        except queue.Empty:
            break
        buffer = np.concatenate([buffer, chunk])

        # Process every ~5 seconds of audio
        if len(buffer) > 16000 * 5:
            # Save chunk temporarily
            import soundfile as sf
            sf.write("temp.wav", buffer, 16000)

            # Run Whisper
            result = model.transcribe("temp.wav", language="en")
            transcript += " " + result["text"]
            text_box.text_area("Live Transcript:", transcript, height=250)

            buffer = np.array([], dtype=np.float32)

# ---------------- Streamlit UI ----------------
st.title("🎙️ Whisper Live Captions")
st.write("Speak into your mic and see real-time captions (powered by Whisper).")

webrtc_streamer(
    key="speech",
    mode=WebRtcMode.SENDONLY,
    audio_receiver_size=256,
    rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
    media_stream_constraints={"audio": True, "video": False},
    audio_processor_factory=AudioProcessor,
)

if st.button("Start Live Transcription"):
    transcribe_stream()
