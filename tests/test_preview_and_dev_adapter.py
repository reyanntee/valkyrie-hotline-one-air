import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch
import wave
from io import BytesIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from dev_adapter import DevelopmentUIAdapter


def fake_wav():
    output = BytesIO()
    with wave.open(output, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(24000)
        handle.writeframes(b"\0\0" * 2400)
    return output.getvalue()


class PreviewAndDevAdapterAPITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name)
        self.audio = self.data / "audio"
        self.patches = [
            patch.object(app, "DATA", self.data),
            patch.object(app, "AUDIO_DIR", self.audio),
            patch.object(app, "PREVIEW_FILE", self.data / "preview_turns.json"),
            patch.object(app, "CONVERSATION_FILE", self.data / "conversation.json"),
            patch.object(app, "INPUTS_FILE", self.data / "incoming_events.json"),
            patch.object(app, "RUNTIME_FILE", self.data / "runtime.json"),
            patch.object(app, "PREVIEW_LOCK", threading.Lock()),
            patch.object(app, "CONVERSATION_LOCK", threading.RLock()),
            patch.object(app, "INPUTS_LOCK", threading.Lock()),
            patch.object(app, "LIVE_TURN_LOCK", threading.Lock()),
            patch.object(app, "DEV_ADAPTER_ENABLED", True),
            patch.object(app, "DEV_UI", DevelopmentUIAdapter(enabled=True)),
            patch.object(app, "TTS_URL", "http://test-tts"),
            patch.object(app, "INFERENCE_MODEL", "gemma4:e4b"),
        ]
        for item in self.patches:
            item.start()
        app.TRIO_STOP_EVENT.clear()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%d" % self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        app.TRIO_STOP_EVENT.clear()
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def request(self, path, payload=None, method=None):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(
            self.base + path,
            data=body,
            headers={"Content-Type": "application/json"} if body is not None else {},
            method=method or ("POST" if body is not None else "GET")
        )
        with urlopen(request, timeout=3) as response:
            raw = response.read()
            content_type = response.headers.get("Content-Type", "")
            if content_type.startswith("application/json"):
                return response.status, json.loads(raw.decode("utf-8"))
            return response.status, raw

    def test_preview_turn_creates_linked_transcript_and_audio_asset(self):
        with patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "generate_live_preview_reply", return_value=(
                 "A test response that sounds natural.",
                 {"model": "gemma4:e4b", "wall_seconds": 0.4}
             )), \
             patch.object(app, "synthesize_preview_audio", return_value=(
                 fake_wav(),
                 {"engine": "pocket-tts-4.0.1", "voice": "anna",
                  "sample_rate": 24000, "first_audio_ms": 150,
                  "generation_ms": 900, "duration_ms": 1000,
                  "real_time_factor": 1.1}
             )):
            status, result = self.request(
                "/api/preview/turn",
                {"role": "freya", "prompt": "React to this idea."}
            )
        self.assertEqual(status, 200)
        turn = result["turn"]
        self.assertEqual(turn["speaker_name"], "Freya")
        self.assertEqual(turn["content"], "A test response that sounds natural.")
        self.assertTrue(turn["preview"])
        self.assertNotIn("audio_file", turn)
        self.assertTrue((self.audio / (turn["turn_id"] + ".wav")).is_file())
        _, conversation = self.request("/api/conversation")
        self.assertEqual(conversation["messages"][0]["turn_id"], turn["turn_id"])
        _, audio = self.request(turn["audio_url"])
        self.assertTrue(audio.startswith(b"RIFF"))

    def test_preview_turn_rejects_unknown_role(self):
        try:
            self.request(
                "/api/preview/turn",
                {"role": "director", "prompt": "Speak."}
            )
        except HTTPError as error:
            self.assertEqual(error.code, 400)
            result = json.loads(error.read().decode("utf-8"))
            self.assertEqual(result["error"], "unknown_host")
        else:
            self.fail("Expected an unknown-host validation error")

    def test_preview_turn_requires_ready_tts(self):
        with patch.object(app, "tts_state", return_value={"status": "unavailable"}):
            try:
                self.request("/api/preview/turn", {"role": "freya", "prompt": "Speak."})
            except HTTPError as error:
                self.assertEqual(error.code, 503)
                payload = json.loads(error.read().decode("utf-8"))
                self.assertEqual(payload["error"], "tts_unavailable")
            else:
                self.fail("Expected a TTS readiness error")

    def test_dev_adapter_controls_caption_and_reports_browser_state(self):
        turn_id = "a" * 32
        self.audio.mkdir(parents=True)
        (self.audio / (turn_id + ".wav")).write_bytes(fake_wav())
        app.save_preview_turn({
            "schema_version": 1, "turn_id": turn_id, "speaker_id": "freya",
            "speaker_name": "Freya", "content": "A visible test caption.",
            "created_at": "2026-12-21T00:00:00+00:00",
            "audio_file": turn_id + ".wav",
            "audio_url": "/api/preview/audio/" + turn_id + ".wav",
            "preview": True
        })
        _, connected = self.request("/api/dev/ui/connect", {})
        client_id = connected["client_id"]
        status, queued = self.request(
            "/api/dev/ui/control",
            {"action": "caption_show", "turn_id": turn_id}
        )
        self.assertEqual(status, 202)
        command_id = queued["command"]["command_id"]
        _, command_response = self.request(
            "/api/dev/ui/command?client_id=" + client_id
        )
        self.assertEqual(command_response["command"]["command_id"], command_id)
        self.request("/api/dev/ui/ack", {
            "client_id": client_id, "command_id": command_id,
            "status": "caption_shown"
        })
        self.request("/api/dev/ui/heartbeat", {
            "client_id": client_id,
            "playback": {
                "state": "playing", "turn_id": turn_id,
                "position_ms": 400, "duration_ms": 1000
            },
            "caption": {
                "visible": True, "turn_id": turn_id,
                "speaker": "Freya", "text": "A visible test caption."
            }
        })
        _, state = self.request("/api/dev/ui/state")
        self.assertTrue(state["client_connected"])
        self.assertEqual(state["playback"]["state"], "playing")
        self.assertTrue(state["caption"]["visible"])
        self.assertEqual(state["last_ack"]["status"], "caption_shown")

    def test_dev_control_rejects_unknown_turn(self):
        _, connected = self.request("/api/dev/ui/connect", {})
        try:
            self.request("/api/dev/ui/control", {
                "action": "play", "turn_id": "b" * 32
            })
        except HTTPError as error:
            self.assertEqual(error.code, 404)
        else:
            self.fail("Expected unknown turn to be rejected")

    def test_trio_safe_stop_queues_preview_audio_stop(self):
        _, connected = self.request("/api/dev/ui/connect", {})
        client_id = connected["client_id"]
        status, result = self.request("/api/trio/stop", {})
        self.assertEqual(status, 200)
        self.assertTrue(result["runtime"]["stop_latched"])
        self.assertTrue(result["preview_stop_queued"])
        _, polled = self.request(
            "/api/dev/ui/command?client_id=" + client_id
        )
        self.assertEqual(polled["command"]["action"], "stop")

    def test_director_input_persists_in_shared_conversation_and_inbox(self):
        status, result = self.request(
            "/api/director/input",
            {"message": "Freya, open with one thought about the fictional market."}
        )
        self.assertEqual(status, 202)
        self.assertEqual(result["delivery"], "queued")
        _, conversation = self.request("/api/conversation")
        self.assertEqual(len(conversation["messages"]), 1)
        self.assertEqual(conversation["messages"][0]["speaker_id"], "user")
        self.assertEqual(conversation["messages"][0]["status"], "pending")
        self.assertEqual(len(conversation["pending_inputs"]), 1)

    def test_trio_start_requires_ready_tts_and_installed_inference_model(self):
        with patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "inference_state", return_value={
                 "provider": "ollama", "status": "ready",
                 "available_models": ["gemma4:e4b"], "loaded_models": []
             }), \
             patch.object(app, "start_trio_runtime", return_value={
                 "started": True, "already_running": False,
                 "runtime": {"trio_running": True, "director_running": True, "stop_latched": False}
             }) as start:
            status, result = self.request("/api/trio/start", {})
        self.assertEqual(status, 200)
        self.assertTrue(result["started"])
        start.assert_called_once_with()

    def test_trio_turn_audio_can_be_fetched_and_remote_play_is_allowed(self):
        turn_id = "c" * 32
        self.audio.mkdir(parents=True)
        audio = fake_wav()
        (self.audio / (turn_id + ".wav")).write_bytes(audio)
        app.save_conversation_message({
            "schema_version": 1, "turn_id": turn_id, "event_id": "evt",
            "speaker_id": "freya", "speaker_name": "Freya",
            "content": "The harbour should feel like a neighbourhood place.",
            "created_at": "2026-12-21T00:00:00+00:00",
            "audio_file": turn_id + ".wav",
            "audio_url": "/api/preview/audio/" + turn_id + ".wav",
            "trio_turn": True, "preview": False,
            "tts": {"engine": "pocket-tts-4.0.1", "voice": "anna"}
        })
        _, body = self.request("/api/preview/audio/" + turn_id + ".wav")
        self.assertTrue(body.startswith(b"RIFF"))
        _, connected = self.request("/api/dev/ui/connect", {})
        status, queued = self.request("/api/dev/ui/control", {
            "action": "play", "turn_id": turn_id
        })
        self.assertEqual(status, 202)
        _, polled = self.request(
            "/api/dev/ui/command?client_id=" + connected["client_id"]
        )
        self.assertEqual(polled["command"]["action"], "play")
        self.assertEqual(polled["command"]["turn_id"], turn_id)


if __name__ == "__main__":
    unittest.main()