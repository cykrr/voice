import threading
import time
import sounddevice as sd

import whisper
from openwakeword.model import Model

import numpy as np
import torch

from .intent import handle_intent

# Wakeword model
model = Model()
whisper_model = whisper.load_model("base")



from .config import FRAME_SIZE, MAX_RECORD_SECONDS, SAMPLE_RATE, THRESHOLD, SILENCE_SECONDS

def audio_callback(indata, frames, time_, status):
    if status:
        print(status)
    audio_frame = indata[:, 0]  # mono
    audio_int16 = (audio_frame * 32767).astype(np.int16)
    prediction = model.predict(audio_int16)
    wakeword, score = max(prediction.items(), key=lambda x: x[1])

    if not recording and score > THRESHOLD:
        print(f"Wakeword {wakeword} detected: {score:.2f}")
        start_recording()

# VAD model (Silero)
vad_model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils

recording = False
audio_buffer = []

def start_recording():
    global recording, audio_buffer
    recording = True
    audio_buffer = []
    threading.Thread(target=record_and_transcribe).start()

def record_and_transcribe():
    global recording, audio_buffer
    print("Recording...")
    start_time = time.time()
    silence_start = None

    with sd.InputStream(channels=1, samplerate=SAMPLE_RATE, blocksize=FRAME_SIZE, dtype='float32',
                        callback=lambda indata, f, t, s: audio_buffer.append(indata.copy())):
        while True:
            if time.time() - start_time >= MAX_RECORD_SECONDS:
                break

            # Run VAD on the last ~0.5s of audio
            if len(audio_buffer) * FRAME_SIZE >= 512:
                samples = np.concatenate(audio_buffer, axis=0).flatten()
                chunk = samples[-512:]
                wav = torch.from_numpy(chunk).float().unsqueeze(0)
                speech_prob = vad_model(wav.squeeze(), SAMPLE_RATE).item()

                if speech_prob < 0.5:  # silence
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start >= SILENCE_SECONDS:
                        break
                else:
                    silence_start = None

            time.sleep(0.05)

    sd.stop()
    audio_np = np.concatenate(audio_buffer).squeeze()
    result = whisper_model.transcribe(audio_np, fp16=False)
    print("Transcription:", result["text"])
    handle_intent(result['text'])
    recording = False

with sd.InputStream(channels=1, samplerate=SAMPLE_RATE, blocksize=FRAME_SIZE, callback=audio_callback):
    print("Listening...")
    while True:
        time.sleep(1)
