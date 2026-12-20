from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
import threading
import time

import numpy as np
import scipy.io.wavfile
import scipy.signal
import torch
from pocket_tts import TTSModel

HOST = os.environ.get("POCKET_TTS_HOST", "0.0.0.0")
PORT = int(os.environ.get("POCKET_TTS_PORT", "8001"))
CPU_THREADS = max(1, min(4, int(os.environ.get("POCKET_TTS_THREADS", "2"))))
ROLE_VOICES = {
    "freya": "jane",
    "silmeria": "eve",
    "lenneth": "mary",
}
MAX_TEXT_LENGTH = 1200
MODEL = None
VOICE_STATES = {}
MODEL_LOCK = threading.Lock()


def json_response(handler, status: int, value: dict) -> None:
    body = json.dumps(value, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.end_headers()
    handler.wfile.write(body)


def warm_model() -> None:
    global MODEL, VOICE_STATES
    if torch.version.cuda is not None:
        raise RuntimeError("Pocket TTS sidecar requires a CPU-only PyTorch build")
    torch.set_num_threads(CPU_THREADS)
    torch.set_num_interop_threads(1)
    MODEL = TTSModel.load_model(language="english")
    VOICE_STATES = {
        role: MODEL.get_state_for_audio_prompt(voice)
        for role, voice in ROLE_VOICES.items()
    }


def enhance_speech_clarity(samples: np.ndarray, sample_rate: int) -> np.ndarray:
    """Apply gentle podcast speech cleanup and consistent voice leveling."""
    audio = np.asarray(samples, dtype=np.float64).reshape(-1)
    if audio.size < 64 or sample_rate < 8000:
        return np.asarray(samples, dtype=np.float32)

    # Remove low-frequency rumble, then add a restrained presence lift for diction.
    high_pass = scipy.signal.butter(
        2, 75.0, btype="highpass", fs=sample_rate, output="sos"
    )
    audio = scipy.signal.sosfiltfilt(high_pass, audio)

    frequency = min(2800.0, sample_rate * 0.35)
    q_value = 0.9
    gain_db = 1.2
    amplitude = 10 ** (gain_db / 40.0)
    omega = 2.0 * np.pi * frequency / sample_rate
    alpha = np.sin(omega) / (2.0 * q_value)
    cosine = np.cos(omega)
    b = np.array([
        1.0 + alpha * amplitude,
        -2.0 * cosine,
        1.0 - alpha * amplitude
    ])
    a = np.array([
        1.0 + alpha / amplitude,
        -2.0 * cosine,
        1.0 - alpha / amplitude
    ])
    audio = scipy.signal.filtfilt(b / a[0], a / a[0], audio)

    # Catch only occasional peaks; preserve the voice's natural dynamics.
    magnitude = np.abs(audio)
    threshold = 0.70
    compressed = np.where(
        magnitude > threshold,
        threshold + (magnitude - threshold) / 1.8,
        magnitude
    )
    audio = np.sign(audio) * compressed

    # Level hosts consistently while keeping at least 1 dB of peak headroom.
    rms = float(np.sqrt(np.mean(np.square(audio))))
    peak = float(np.max(np.abs(audio)))
    target_rms = 10 ** (-19.0 / 20.0)
    peak_ceiling = 10 ** (-1.0 / 20.0)
    gain = min(target_rms / max(rms, 1e-8), 1.8)
    if peak > 0:
        gain = min(gain, peak_ceiling / peak)
    audio *= gain
    return np.clip(audio, -peak_ceiling, peak_ceiling).astype(np.float32)


class Handler(BaseHTTPRequestHandler):
    server_version = "ValkyriePocketTTS/0.1"

    def do_GET(self) -> None:
        if self.path == "/health":
            return json_response(self, 200, {
                "ok": MODEL is not None,
                "engine": "pocket-tts",
                "version": "4.0.1",
                "device": "cpu",
                "cpu_threads": CPU_THREADS,
                "cuda_build": torch.version.cuda is not None,
                "loaded": MODEL is not None,
                "processing": "speech-clarity-v1",
                "voices": ROLE_VOICES,
            })
        if self.path == "/voices":
            return json_response(self, 200, {
                "ok": True, "voices": ROLE_VOICES
            })
        return json_response(self, 404, {"error": "not_found"})

    def do_POST(self) -> None:
        if self.path != "/synthesize":
            return json_response(self, 404, {"error": "not_found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 8192:
                return json_response(self, 413, {"error": "payload_too_large"})
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            role = data.get("role")
            text = data.get("text")
            if role not in ROLE_VOICES:
                return json_response(self, 400, {"error": "unknown_voice_role"})
            if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT_LENGTH:
                return json_response(self, 400, {"error": "invalid_text"})
            if MODEL is None or role not in VOICE_STATES:
                return json_response(self, 503, {"error": "model_not_ready"})

            with MODEL_LOCK:
                started = time.perf_counter()
                first_chunk_seconds = None
                chunks = []
                for chunk in MODEL.generate_audio_stream(
                    VOICE_STATES[role], text.strip(), copy_state=True
                ):
                    if first_chunk_seconds is None:
                        first_chunk_seconds = time.perf_counter() - started
                    chunks.append(chunk.detach().cpu())
                generation_seconds = time.perf_counter() - started

            if not chunks:
                return json_response(self, 502, {"error": "no_audio_generated"})
            audio = torch.cat(chunks).numpy().astype(np.float32, copy=False)
            sample_rate = int(MODEL.sample_rate)
            audio = enhance_speech_clarity(audio, sample_rate)
            duration_seconds = len(audio) / sample_rate
            output = BytesIO()
            scipy.io.wavfile.write(output, sample_rate, audio)
            wav_bytes = output.getvalue()

            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(wav_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-TTS-Engine", "pocket-tts-4.0.1")
            self.send_header("X-TTS-Voice", ROLE_VOICES[role])
            self.send_header("X-TTS-Processing", "speech-clarity-v1")
            self.send_header("X-TTS-Sample-Rate", str(sample_rate))
            self.send_header("X-TTS-First-Audio-Ms", str(round((first_chunk_seconds or 0) * 1000)))
            self.send_header("X-TTS-Generation-Ms", str(round(generation_seconds * 1000)))
            self.send_header("X-TTS-Duration-Ms", str(round(duration_seconds * 1000)))
            self.send_header(
                "X-TTS-Real-Time-Factor",
                str(round(duration_seconds / max(generation_seconds, 1e-6), 3))
            )
            self.end_headers()
            self.wfile.write(wav_bytes)
        except (ValueError, UnicodeDecodeError, TypeError, AttributeError):
            json_response(self, 400, {"error": "invalid_json"})
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            print("TTS synthesis failed:", type(exc).__name__, flush=True)
            try:
                json_response(self, 502, {"error": "synthesis_failed"})
            except (BrokenPipeError, ConnectionResetError):
                return

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    print("Loading Pocket TTS on CPU...", flush=True)
    warm_model()
    print(
        json.dumps({
            "ready": True,
            "sample_rate": MODEL.sample_rate,
            "cpu_threads": CPU_THREADS,
            "voices": ROLE_VOICES,
        }),
        flush=True,
    )
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()