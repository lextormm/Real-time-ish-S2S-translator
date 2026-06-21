import queue
import time

import numpy as np
import pyaudio
from utils import audio_queue, is_speech

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
import utils

MAX_SILENCE_DURATION = 0.6  

def audio_capture():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

    print("Calibrating microphone noise... Please stay quiet for a moment.")
    calibration_rms = []
    for _ in range(int(RATE / CHUNK * 0.5)):
        try:
            data = stream.read(CHUNK, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.int16)
            calibration_rms.append(utils.calculate_rms(audio_data))
        except Exception:
            pass
    
    avg_rms = np.mean(calibration_rms) if calibration_rms else 50.0
    # Set the speech threshold dynamically (at least 80, at most 500, but typically 1.8x noise floor)
    utils.speech_threshold = max(80.0, min(500.0, avg_rms * 1.8))
    print(f"Calibration complete! Ambient noise: {avg_rms:.1f} RMS. Threshold: {utils.speech_threshold:.1f} RMS.")
    print("Ready! Speak now...")

    accumulated_audio = np.array([], dtype=np.int16)
    is_currently_speech = False
    last_speech_time = time.time()

    try:
        while True:
            data = stream.read(CHUNK, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.int16)
            
            if is_speech(audio_data, utils.speech_threshold):
                if not is_currently_speech:
                    is_currently_speech = True
                    accumulated_audio = np.array([], dtype=np.int16)
                last_speech_time = time.time()
                accumulated_audio = np.concatenate((accumulated_audio, audio_data))
            elif is_currently_speech and (time.time() - last_speech_time) <= MAX_SILENCE_DURATION:
                accumulated_audio = np.concatenate((accumulated_audio, audio_data))
            else:
                if len(accumulated_audio) > 0:
                    # Discard audio chunks shorter than 0.4 seconds to filter out keyboard clicks/pops
                    if len(accumulated_audio) >= RATE * 0.4:
                        audio_queue.put(accumulated_audio.copy())
                    accumulated_audio = np.array([], dtype=np.int16)
                is_currently_speech = False
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()