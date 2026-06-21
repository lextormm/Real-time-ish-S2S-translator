# Real-time-ish S2S Translator

A small speech-to-speech translation prototype that records spoken audio, translates it to English with OpenAI Whisper, synthesizes the translated text with OpenAI TTS, and plays the result back.

The project includes:

- `main.py` - terminal-based real-time-ish microphone loop.
- `gradio_app.py` - Gradio interface for recording short clips and viewing latency stats.
- `audio_capture.py` - microphone capture and speech detection.
- `translate_and_synthesize.py` - translation, speech synthesis, and playback loop.

## Requirements

- Python 3.10+
- A working microphone and speakers
- An OpenAI API key

On Windows, `pyaudio` may require a compatible wheel if regular installation fails.

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file:

```bash
copy .env.example .env
```

Then set your API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

## Run The Console App

```bash
python main.py
```

Speak into the microphone. The app detects speech, translates it to English, prints the translated text, and plays synthesized English audio.

Press `Ctrl+C` to stop.

## Run The Gradio Demo

```bash
python gradio_app.py
```

Open the local Gradio URL in your browser, record a short utterance, and click **Translate & Synthesize**.

## Notes

- The app translates speech into English.
- Generated audio files and local environment files are intentionally ignored by Git.
- This is a prototype, so latency and speech detection quality depend on microphone quality, ambient noise, and network/API response time.
