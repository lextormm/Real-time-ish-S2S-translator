import os
import sys
from threading import Thread

# Reconfigure stdout to support UTF-8 formatting on Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Suppress Pygame welcome support message before importing anything that might trigger it
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"

from audio_capture import audio_capture
from translate_and_synthesize import translate_and_synthesize

def print_welcome_banner():
    banner = """
==================================================================
   >>>   REAL-TIME SPEECH-TO-SPEECH TRANSLATOR (TO ENGLISH)   <<<
==================================================================
  - Powered by OpenAI Whisper & TTS APIs
  - Input: Speak in ANY language
  - Output: Translated English speech & text
==================================================================
    * Press Ctrl+C in the terminal to stop at any time *
==================================================================
"""
    print(banner)

def main():
    print_welcome_banner()

    # Start audio capture and translation/synthesis threads
    audio_thread = Thread(target=audio_capture, daemon=True)
    translate_thread = Thread(target=translate_and_synthesize, daemon=True)

    audio_thread.start()
    translate_thread.start()

    try:
        # Keep the main thread alive while background threads run
        while True:
            audio_thread.join(timeout=1.0)
            translate_thread.join(timeout=1.0)
            if not audio_thread.is_alive() or not translate_thread.is_alive():
                break
    except KeyboardInterrupt:
        print("\n\nStopping translator... Thank you!")
        sys.exit(0)

if __name__ == "__main__":
    main()