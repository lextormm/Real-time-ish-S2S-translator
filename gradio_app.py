import os
import time
import tempfile
import soundfile as sf
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI()


def process_audio_file(file_path, target_language="en"):
    
    data, samplerate = sf.read(file_path)
    audio_duration = len(data) / float(samplerate)

    timings = {}

    # 1) Whisper translate (direct translation to English)
    asr_start = time.time()
    with open(file_path, "rb") as f:
        asr_resp = client.audio.translations.create(model="whisper-1", file=f)
    asr_end = time.time()
    timings["asr_latency_s"] = asr_end - asr_start

    translated_text = getattr(asr_resp, "text", "").strip()

    # 2) Synthesize using OpenAI TTS
    tts_start = time.time()
    try:
        tts_resp = client.audio.speech.create(model="tts-1", voice="alloy", input=translated_text, response_format="wav")
        # prefer stream_to_file when present
        tmp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tmp_wav.close()
        try:
            if hasattr(tts_resp, "stream_to_file"):
                tts_resp.stream_to_file(tmp_wav.name)
                speech_path = tmp_wav.name
            else:
                # try writing raw bytes
                content = getattr(tts_resp, "read", lambda: None)()
                if content:
                    with open(tmp_wav.name, "wb") as fh:
                        fh.write(content)
                    speech_path = tmp_wav.name
                else:
                    speech_path = None
        except Exception:
            speech_path = None
    except Exception as e:
        speech_path = None
        print("TTS error:", e)
    tts_end = time.time()
    timings["tts_latency_s"] = tts_end - tts_start

    total_processing = timings["asr_latency_s"] + timings["tts_latency_s"]
    timings["total_latency_s"] = total_processing
    timings["rtf"] = total_processing / max(1e-6, audio_duration)

    return {
        "translated_text": translated_text,
        "speech_path": speech_path,
        "audio_duration_s": audio_duration,
        "timings": timings,
    }


if __name__ == "__main__":
    try:
        import gradio as gr

        with gr.Blocks() as demo:
            gr.Markdown("## Real-time-ish S2S demo (short clips)")
            with gr.Row():
                inp = gr.Audio(sources=["microphone"], type="filepath", label="Record short utterance")
                btn = gr.Button("Translate & Synthesize")
            out_text = gr.Textbox(label="Translated text")
            out_audio = gr.Audio(label="Synthesized speech")
            out_stats = gr.JSON(label="Latency & RTF")

            def run_translate(file_path):
                if not file_path:
                    return "", None, {}
                res = process_audio_file(file_path)
                return res["translated_text"], res.get("speech_path"), res["timings"]

            btn.click(run_translate, inputs=inp, outputs=[out_text, out_audio, out_stats])

        demo.launch(server_name="0.0.0.0", share=False)
    except Exception as e:
        print("Gradio failed to start:", e)