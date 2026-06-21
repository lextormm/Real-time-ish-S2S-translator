import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
import queue
import time

import numpy as np
import pygame

audio_queue = queue.Queue()

# Shared speech threshold (will be dynamically calibrated on startup)
speech_threshold = 120.0

def is_speech(audio_data, threshold=None):
    if threshold is None:
        threshold = speech_threshold
    return calculate_rms(audio_data) > threshold

def calculate_rms(audio_data):
    return np.sqrt(np.mean(np.square(audio_data.astype(np.float32)), axis=-1))

def play_audio(file_path):
    pygame.mixer.music.load(str(file_path))
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)

# Initialize Pygame for audio playback
pygame.init()
pygame.mixer.init()