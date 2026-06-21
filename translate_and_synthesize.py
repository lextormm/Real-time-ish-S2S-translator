import os
import time
from dotenv import load_dotenv

# Load environment variables from .env first
load_dotenv()

from openai import OpenAI
import utils
from utils import audio_queue, calculate_rms, play_audio
from audio_capture import RATE
import soundfile as sf

# Initialize OpenAI Client (automatically reads OPENAI_API_KEY from environment)
client = OpenAI()

def translate_and_synthesize():
    """Reads audio chunks from queue, translates them using OpenAI Whisper,
    synthesizes speech in English using OpenAI TTS, and plays it back."""
    audio_file_path = 'temp_audio_chunk.wav'
    speech_file_path = 'speech_output.wav'

    print("Translation engine is active. Ready to translate...")

    while True:
        try:
            audio_data = audio_queue.get()
            if audio_data.size == 0:
                continue

            rms_energy = calculate_rms(audio_data)
            if rms_energy < utils.speech_threshold:
                continue

            # Write the recorded chunk to a local file
            sf.write(audio_file_path, audio_data, RATE)

            # 1. Translate the spoken audio to English text using Whisper translation
            with open(audio_file_path, "rb") as audio_file:
                translation = client.audio.translations.create(
                    model="whisper-1", 
                    file=audio_file
                )
            
            translated_text = translation.text.strip()
            if not translated_text:
                continue

            # Skip common Whisper hallucinations on low energy static/background noise
            clean_text = translated_text.lower().rstrip(".,!?* ")
            hallucinations = {"thank you", "thanks", "bye", "bye-bye", "you", "yeah", "oh", "okay", "go", "thanks for watching", "thank you for watching"}
            if rms_energy < (utils.speech_threshold * 2) and clean_text in hallucinations:
                continue

            print(f"\n[Translated Text] >> {translated_text}")

            # 2. Synthesize the translated English text to speech using OpenAI TTS
            try:
                response = client.audio.speech.create(
                    model="tts-1",
                    voice="alloy",
                    input=translated_text,
                    response_format="wav"  # Force output as WAV format
                )
                
                # Stream the synthesized audio directly to the speech output file
                response.stream_to_file(speech_file_path)

                # Play the synthesized speech
                play_audio(speech_file_path)

            except Exception as e:
                print(f"Error in speech synthesis: {e}")

        except Exception as e:
            print(f"Error in translation loop: {e}")
        finally:
            # Clean up temporary audio files if they exist
            if os.path.exists(audio_file_path):
                try:
                    os.remove(audio_file_path)
                except Exception:
                    pass