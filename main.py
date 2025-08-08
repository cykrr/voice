import sounddevice as sd
import numpy as np
from openwakeword.model import Model

model = Model()

# 16kHz, 80ms = 1280 samples (mono, 16-bit)
FRAME_DURATION_MS = 80
SAMPLE_RATE = 16000
FRAME_SIZE = int(SAMPLE_RATE * FRAME_DURATION_MS / 1000)

def audio_callback(indata, frames, time, status):
    if status:
        print(status)
    audio_frame = indata[:, 0]  # mono
    audio_int16 = (audio_frame * 32767).astype(np.int16)
    prediction = model.predict(audio_int16)
    wakeword, score = max(prediction.items(), key=lambda x: x[1])

    if score > THRESHOLD:
        print(f"Wakeword {wakeword}: {score}!")

THRESHOLD = 0.2  # adjust based on your model output scale

with sd.InputStream(channels=1, samplerate=SAMPLE_RATE, blocksize=FRAME_SIZE, callback=audio_callback):
    print("Listening...")
    import time
    while True:
        time.sleep(1)

