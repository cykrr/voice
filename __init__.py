import numpy as np
import torch
import queue
import threading
import time
import torchaudio

from .config import FRAME_SIZE, SAMPLE_RATE, THRESHOLD
from .intent import handle_intent
from .record import audio_callback, start_recording
from .mqtt import publish

import sounddevice as sd

with sd.InputStream(channels=1, samplerate=SAMPLE_RATE, blocksize=FRAME_SIZE, callback=audio_callback):
    print("Listening...")
    while True:
        time.sleep(1)
