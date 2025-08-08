import sounddevice as sd
import numpy as np
from openwakeword.model import Model
import whisper
import queue
import threading

model = Model()
whisper_model = whisper.load_model("base")

FRAME_DURATION_MS = 80
SAMPLE_RATE = 16000
FRAME_SIZE = int(SAMPLE_RATE * FRAME_DURATION_MS / 1000)
THRESHOLD = 0.2

q = queue.Queue()
recording = False

def audio_callback(indata, frames, time, status):
    if status:
        print(status)
    audio_frame = indata[:, 0]  # mono
    audio_int16 = (audio_frame * 32767).astype(np.int16)
    prediction = model.predict(audio_int16)
    wakeword, score = max(prediction.items(), key=lambda x: x[1])

    if not recording and score > THRESHOLD:
        print(f"Wakeword {wakeword} detected: {score}!")
        start_recording()

def start_recording():
    global recording
    recording = True
    threading.Thread(target=record_and_transcribe).start()

def record_and_transcribe():
    duration_sec = 5
    print("Recording for command...")
    recording_data = sd.rec(int(duration_sec * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='float32')
    sd.wait()
    audio_np = np.squeeze(recording_data)
    # Save to WAV or directly pass numpy to whisper
    result = whisper_model.transcribe(audio_np, fp16=False)
    print("Transcription:", result["text"])
    global recording
    recording = False

with sd.InputStream(channels=1, samplerate=SAMPLE_RATE, blocksize=FRAME_SIZE, callback=audio_callback):
    print("Listening...")
    import time
    while True:
        time.sleep(1)

