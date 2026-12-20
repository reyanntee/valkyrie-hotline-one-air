from __future__ import annotations

from collections import deque
import re
import threading
import time
import uuid


TURN_ID = re.compile(r"^[0-9a-f]{32}$")
CLIENT_ID = re.compile(r"^[0-9a-f]{32}$")
ACTIONS = {"play", "pause", "stop", "caption_show", "caption_hide"}
ACK_STATES = {"started", "paused", "stopped", "ended", "failed", "caption_shown", "caption_hidden"}


class DevelopmentUIAdapter:
    """Development-only command/telemetry bridge for one local WebUI client."""

    def __init__(self, enabled: bool = False, heartbeat_timeout: float = 8.0):
        self.enabled = bool(enabled)
        self.heartbeat_timeout = heartbeat_timeout
        self._lock = threading.RLock()
        self._client_id = None
        self._last_heartbeat = 0.0
        self._commands = deque(maxlen=32)
        self._command_status = {}
        self._playback = {
            "state": "idle", "turn_id": None, "position_ms": 0,
            "duration_ms": 0, "error": None, "updated_at": None
        }
        self._caption = {
            "visible": False, "turn_id": None, "speaker": None,
            "text": None, "state": "hidden", "updated_at": None
        }
        self._last_ack = None

    def _require_enabled(self):
        if not self.enabled:
            raise PermissionError("development_adapter_disabled")

    def connect(self):
        self._require_enabled()
        with self._lock:
            client_id = uuid.uuid4().hex
            self._client_id = client_id
            self._last_heartbeat = time.monotonic()
            self._commands.clear()
            self._command_status.clear()
            self._playback.update({
                "state": "idle", "turn_id": None, "position_ms": 0,
                "duration_ms": 0, "error": None, "updated_at": time.time()
            })
            self._caption.update({
                "visible": False, "turn_id": None, "speaker": None,
                "text": None, "state": "hidden", "updated_at": time.time()
            })
            self._last_ack = None
            return {"ok": True, "client_id": client_id}

    def _check_client(self, client_id):
        self._require_enabled()
        if not isinstance(client_id, str) or not CLIENT_ID.fullmatch(client_id):
            raise ValueError("invalid_client_id")
        if client_id != self._client_id:
            raise PermissionError("unknown_webui_client")

    def enqueue(self, action, turn_id):
        self._require_enabled()
        if not isinstance(action, str) or action not in ACTIONS:
            raise ValueError("unsupported_ui_action")
        if action in {"play", "caption_show"}:
            if not isinstance(turn_id, str) or not TURN_ID.fullmatch(turn_id):
                raise ValueError("invalid_turn_id")
        elif turn_id is not None and (
            not isinstance(turn_id, str) or not TURN_ID.fullmatch(turn_id)
        ):
            raise ValueError("invalid_turn_id")
        with self._lock:
            if not self._client_id or time.monotonic() - self._last_heartbeat > self.heartbeat_timeout:
                raise RuntimeError("webui_client_not_connected")
            if len(self._commands) >= self._commands.maxlen:
                raise RuntimeError("ui_command_queue_full")
            command = {
                "command_id": uuid.uuid4().hex,
                "action": action,
                "turn_id": turn_id,
                "created_at": time.time()
            }
            self._commands.append(command)
            self._command_status[command["command_id"]] = "queued"
            return {"ok": True, "command": command}

    def poll(self, client_id):
        with self._lock:
            self._check_client(client_id)
            self._last_heartbeat = time.monotonic()
            if not self._commands:
                return {"ok": True, "command": None}
            command = self._commands.popleft()
            self._command_status[command["command_id"]] = "delivered"
            return {"ok": True, "command": command}

    def heartbeat(self, client_id, playback, caption):
        with self._lock:
            self._check_client(client_id)
            self._last_heartbeat = time.monotonic()
            if not isinstance(playback, dict) or not isinstance(caption, dict):
                raise ValueError("invalid_ui_telemetry")
            state = playback.get("state")
            if state not in {"idle", "loading", "playing", "paused", "ended", "error"}:
                raise ValueError("invalid_playback_state")
            turn_id = playback.get("turn_id")
            if turn_id is not None and (not isinstance(turn_id, str) or not TURN_ID.fullmatch(turn_id)):
                raise ValueError("invalid_turn_id")
            position = playback.get("position_ms", 0)
            duration = playback.get("duration_ms", 0)
            if (not isinstance(position, int) or isinstance(position, bool) or position < 0 or
                    not isinstance(duration, int) or isinstance(duration, bool) or duration < 0):
                raise ValueError("invalid_playback_position")
            visible = caption.get("visible")
            if not isinstance(visible, bool):
                raise ValueError("invalid_caption_state")
            caption_turn = caption.get("turn_id")
            if caption_turn is not None and (
                not isinstance(caption_turn, str) or not TURN_ID.fullmatch(caption_turn)
            ):
                raise ValueError("invalid_caption_turn_id")
            speaker = caption.get("speaker")
            text = caption.get("text")
            if speaker is not None and (not isinstance(speaker, str) or len(speaker) > 40):
                raise ValueError("invalid_caption_speaker")
            if text is not None and (not isinstance(text, str) or len(text) > 1200):
                raise ValueError("invalid_caption_text")
            self._playback = {
                "state": state, "turn_id": turn_id,
                "position_ms": min(position, duration) if duration else position,
                "duration_ms": duration,
                "error": str(playback.get("error") or "")[:120] or None,
                "updated_at": time.time()
            }
            self._caption = {
                "visible": visible,
                "turn_id": caption_turn,
                "speaker": speaker,
                "text": text,
                "state": "visible" if visible else "hidden",
                "updated_at": time.time()
            }
            return {"ok": True}

    def acknowledge(self, client_id, command_id, status, error=None):
        with self._lock:
            self._check_client(client_id)
            if not isinstance(command_id, str) or not re.fullmatch(r"[0-9a-f]{32}", command_id):
                raise ValueError("invalid_command_id")
            if status not in ACK_STATES or command_id not in self._command_status:
                raise ValueError("invalid_command_ack")
            self._command_status[command_id] = status
            self._last_ack = {
                "command_id": command_id, "status": status,
                "error": str(error or "")[:160] or None,
                "updated_at": time.time()
            }
            return {"ok": True, "ack": self._last_ack}

    def snapshot(self):
        self._require_enabled()
        with self._lock:
            connected = bool(
                self._client_id and
                time.monotonic() - self._last_heartbeat <= self.heartbeat_timeout
            )
            return {
                "enabled": True,
                "client_connected": connected,
                "client_id": self._client_id if connected else None,
                "playback": dict(self._playback),
                "caption": dict(self._caption),
                "queued_commands": len(self._commands),
                "last_ack": dict(self._last_ack) if self._last_ack else None
            }