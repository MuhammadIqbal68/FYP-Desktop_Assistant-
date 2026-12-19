# stt_engine.py

import sounddevice as sd
import numpy as np
import queue
import time
from faster_whisper import WhisperModel
from pynput import keyboard
import config

class SpeechToText:
    def __init__(self):
        print("Loading Whisper model (first time may take 20-40 seconds)...")
        self.model = WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8")
        self.audio_queue = queue.Queue()
        self.is_listening = False
        print("Whisper model loaded successfully! (English only)\n")

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(status, flush=True)
        self.audio_queue.put(indata.copy())

    def transcribe(self, audio: np.ndarray) -> str:
        if len(audio) < config.SAMPLE_RATE * 0.4:
            return ""

        segments, _ = self.model.transcribe(
            audio,
            language=config.LANGUAGE,
            beam_size=5,
            vad_filter=True
        )
        text = " ".join([seg.text for seg in segments]).strip()
        return text

    def listen_continuous(self):
        self.is_listening = True
        print("[Continuous Mode] Listening... Speak in English.")
        print("Press Ctrl+C to stop.\n")

        audio_buffer = []
        speech_started = False
        last_speech_time = time.time()

        with sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=config.CHUNK_SIZE,
            callback=self._audio_callback
        ):
            while self.is_listening:
                try:
                    chunk = self.audio_queue.get(timeout=1)
                    energy = np.sqrt(np.mean(chunk**2))

                    if energy > config.ENERGY_THRESHOLD:
                        speech_started = True
                        last_speech_time = time.time()
                        audio_buffer.append(chunk)
                    elif speech_started:
                        audio_buffer.append(chunk)
                        if time.time() - last_speech_time > config.SILENCE_DURATION:
                            full_audio = np.concatenate(audio_buffer).flatten()
                            text = self.transcribe(full_audio)
                            if text:
                                print(f">>> You said: {text}\n")
                            else:
                                print("(No clear speech detected)\n")
                            audio_buffer = []
                            speech_started = False
                            print("[Continuous Mode] Listening again...")
                except queue.Empty:
                    continue

    def listen_push_to_talk(self):
        print("[Push-to-Talk Mode]")
        print("→ Hold SPACE to record")
        print("→ Release SPACE to transcribe")
        print("→ Press ESC to exit\n")

        recording = False
        frames = []

        def on_press(key):
            nonlocal recording, frames
            if key == keyboard.Key.space and not recording:
                recording = True
                frames = []
                print("Recording... (release Space when finished)")

        def on_release(key):
            nonlocal recording, frames
            if key == keyboard.Key.space and recording:
                recording = False
                if frames:
                    full_audio = np.concatenate(frames).flatten()
                    text = self.transcribe(full_audio)
                    if text:
                        print(f">>> You said: {text}\n")
                    else:
                        print("(No clear speech detected)\n")
                print("Hold SPACE to speak again...")
            if key == keyboard.Key.esc:
                return False

        stream = sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=config.CHUNK_SIZE,
            callback=lambda indata, frames_, time_info, status:
                frames.append(indata.copy()) if recording else None
        )
        stream.start()

        with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
            listener.join()

        stream.stop()
        stream.close()

    def stop(self):
        self.is_listening = False