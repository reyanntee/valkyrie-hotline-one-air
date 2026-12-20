from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
import json
import os
from pathlib import Path
import re
import threading
import time
import uuid
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from dev_adapter import DevelopmentUIAdapter

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DATA = Path(os.environ.get("VALKYRIE_DATA_DIR", str(ROOT / "data")))
TOPIC_FILE = DATA / "topic.json"
RUNTIME_FILE = DATA / "runtime.json"
INPUTS_FILE = DATA / "incoming_events.json"
MODEL_LAB_FILE = DATA / "model_lab.json"
PREVIEW_FILE = DATA / "preview_turns.json"
CONVERSATION_FILE = DATA / "conversation.json"
AUDIO_DIR = DATA / "audio"
INFERENCE_URL = os.environ.get("VALKYRIE_INFERENCE_URL", "").rstrip("/")
TTS_URL = os.environ.get("VALKYRIE_TTS_URL", "").rstrip("/")
DEV_ADAPTER_ENABLED = os.environ.get("VALKYRIE_DEV_ADAPTER", "false").lower() in ("1", "true", "yes", "on")
DEV_UI = DevelopmentUIAdapter(enabled=DEV_ADAPTER_ENABLED)
INPUTS_LOCK = threading.Lock()
MODEL_LAB_LOCK = threading.Lock()
MODEL_OPERATION_LOCK = threading.Lock()
RUNTIME_LOCK = threading.Lock()
PREVIEW_LOCK = threading.Lock()
CONVERSATION_LOCK = threading.RLock()
LIVE_TURN_LOCK = threading.Lock()
TRIO_THREAD_LOCK = threading.Lock()
TRIO_STOP_EVENT = threading.Event()
TRIO_THREAD = None
INFERENCE_MODEL = os.environ.get("VALKYRIE_INFERENCE_MODEL", "gemma4:e4b")
MAX_PREVIEW_RECORDS = 40
MAX_CONVERSATION_RECORDS = 240
MAX_SHARED_HISTORY_RECORDS = 12
MAX_HOST_TURNS_PER_EVENT = 3
TRIO_OUTPUT_TOKENS = 96
PREVIEW_HOSTS = {
    "freya": {"name": "Freya", "voice": "jane"},
    "silmeria": {"name": "Silmeria", "voice": "eve"},
    "lenneth": {"name": "Lenneth", "voice": "mary"}
}
# Temporary audition lenses only. These are not the unapproved persona-card drafts
# and are not presented as production-approved host cards. The matching voice presets
# are all English with a provisional General American accent direction.
AUDITION_HOST_GUIDANCE = {
    "freya": (
        "Speak with quick, relaxed confidence and a little restrained wit. Bring one wider "
        "cultural or creative angle only when it is tied to a concrete detail already mentioned. "
        "Sound like a perceptive friend, not a columnist or consultant; make the point cleanly "
        "and do not explain it twice."
    ),
    "silmeria": (
        "Be crisp, direct, precise and quietly wry. Test one practical detail, constraint or "
        "trade-off that genuinely moves the discussion forward. Use ordinary words and short "
        "clauses; avoid technical jargon, managerial language, lists and fussy qualifications."
    ),
    "lenneth": (
        "Be warm, calm and thoughtful without sounding solemn or slow. Bring one human consequence "
        "or accessibility consideration tied to an actual detail. Use clear, compassionate everyday "
        "language; avoid moralising, abstract reflection and decorative poetry."
    )
}
MAX_INPUT_LENGTH = 4000
MAX_PENDING_EVENTS = 500
MAX_LAB_RECORDS = 100
MODEL_LAB_MODELS = {
    "nemotron-3.5-bolt:e4b": "Nemotron 3.5 Bolt E4B",
    "gemma4:e4b": "Gemma 4 E4B"
}
MODEL_LAB_CONTEXT = 4096
MODEL_LAB_BATCH = 64
MODEL_LAB_OUTPUT = 64


def now():
    return datetime.now(timezone.utc).isoformat()


def read_json(path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback


def write_json(path, value):
    DATA.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def pending_inputs():
    with INPUTS_LOCK:
        state = read_json(INPUTS_FILE, {"schema_version": 1, "events": []})
        events = state.get("events", []) if isinstance(state, dict) else []
        return [
            event for event in events
            if isinstance(event, dict) and event.get("status") == "pending"
        ][-100:]


def model_lab_records():
    with MODEL_LAB_LOCK:
        state = read_json(MODEL_LAB_FILE, {"schema_version": 1, "records": []})
        records = state.get("records", []) if isinstance(state, dict) else []
        return records[-20:] if isinstance(records, list) else []


def save_model_lab_record(record):
    with MODEL_LAB_LOCK:
        state = read_json(MODEL_LAB_FILE, {"schema_version": 1, "records": []})
        if not isinstance(state, dict) or not isinstance(state.get("records"), list):
            state = {"schema_version": 1, "records": []}
        state["schema_version"] = 1
        state["records"].append(record)
        state["records"] = state["records"][-MAX_LAB_RECORDS:]
        write_json(MODEL_LAB_FILE, state)


def ollama_request(path, payload=None, timeout=2):
    if not INFERENCE_URL:
        raise RuntimeError("inference_adapter_not_configured")
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(
        INFERENCE_URL + path,
        data=body,
        headers={"Content-Type": "application/json"} if body is not None else {},
        method="POST" if body is not None else "GET"
    )
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def inference_state():
    if not INFERENCE_URL:
        return {
            "provider": None, "status": "not_configured", "version": None,
            "loaded": False, "available_models": [], "loaded_models": [],
            "configured_model": INFERENCE_MODEL
        }
    try:
        version = ollama_request("/api/version").get("version")
        tags = ollama_request("/api/tags").get("models", [])
        loaded = ollama_request("/api/ps").get("models", [])
        available_names = [item.get("name") for item in tags if item.get("name")]
        loaded_names = [item.get("name") for item in loaded if item.get("name")]
        if loaded_names:
            status = "model_loaded"
        elif available_names:
            status = "ready"
        else:
            status = "ready_no_models"
        return {
            "provider": "ollama", "status": status, "version": version,
            "loaded": bool(loaded_names), "available_models": available_names,
            "loaded_models": loaded_names, "configured_model": INFERENCE_MODEL
        }
    except Exception as exc:
        return {
            "provider": "ollama", "status": "unavailable", "version": None,
            "loaded": False, "available_models": [], "loaded_models": [],
            "configured_model": INFERENCE_MODEL, "error": type(exc).__name__
        }


def tts_state():
    if not TTS_URL:
        return {"status": "not_configured", "loaded": False, "engine": None}
    try:
        request = Request(TTS_URL + "/health", method="GET")
        with urlopen(request, timeout=2) as response:
            state = json.loads(response.read().decode("utf-8"))
        return {
            "status": "ready" if state.get("ok") and state.get("loaded") else "loading",
            "loaded": bool(state.get("loaded")),
            "engine": state.get("engine", "pocket-tts"),
            "version": state.get("version"),
            "device": state.get("device", "cpu"),
            "processing": state.get("processing"),
            "voices": state.get("voices", {})
        }
    except Exception as exc:
        return {
            "status": "unavailable", "loaded": False,
            "engine": "pocket-tts", "error": type(exc).__name__
        }


def preview_turn_records():
    with PREVIEW_LOCK:
        state = read_json(PREVIEW_FILE, {"schema_version": 1, "records": []})
        records = state.get("records", []) if isinstance(state, dict) else []
        return records[-MAX_PREVIEW_RECORDS:] if isinstance(records, list) else []


def public_preview_turn_records():
    return [
        {key: value for key, value in record.items() if key != "audio_file"}
        for record in preview_turn_records()
    ]


def save_preview_turn(record):
    with PREVIEW_LOCK:
        state = read_json(PREVIEW_FILE, {"schema_version": 1, "records": []})
        if not isinstance(state, dict) or not isinstance(state.get("records"), list):
            state = {"schema_version": 1, "records": []}
        state["schema_version"] = 1
        state["records"].append(record)
        removed = state["records"][:-MAX_PREVIEW_RECORDS]
        state["records"] = state["records"][-MAX_PREVIEW_RECORDS:]
        write_json(PREVIEW_FILE, state)
        for old in removed:
            name = old.get("audio_file") if isinstance(old, dict) else None
            if isinstance(name, str) and name.endswith(".wav") and Path(name).name == name:
                try:
                    (AUDIO_DIR / name).unlink()
                except OSError:
                    pass




def conversation_state():
    with CONVERSATION_LOCK:
        state = read_json(CONVERSATION_FILE, {
            "schema_version": 1, "messages": [], "next_host_index": 0,
            "updated_at": None
        })
        if not isinstance(state, dict) or not isinstance(state.get("messages"), list):
            state = {
                "schema_version": 1, "messages": [], "next_host_index": 0,
                "updated_at": None
            }
        return state


def conversation_records():
    return conversation_state().get("messages", [])[-MAX_CONVERSATION_RECORDS:]


def public_conversation_records():
    return [
        {key: value for key, value in record.items() if key != "audio_file"}
        for record in conversation_records()
    ]


def public_all_messages():
    messages = public_conversation_records() + public_preview_turn_records()
    messages.sort(key=lambda item: item.get("created_at", ""))
    return messages[-MAX_CONVERSATION_RECORDS:]


def save_conversation_message(record):
    with CONVERSATION_LOCK:
        state = conversation_state()
        state["schema_version"] = 1
        state.setdefault("next_host_index", 0)
        state["messages"].append(record)
        removed = state["messages"][:-MAX_CONVERSATION_RECORDS]
        state["messages"] = state["messages"][-MAX_CONVERSATION_RECORDS:]
        state["updated_at"] = now()
        write_json(CONVERSATION_FILE, state)
        for old in removed:
            name = old.get("audio_file") if isinstance(old, dict) else None
            if isinstance(name, str) and name.endswith(".wav") and Path(name).name == name:
                try:
                    (AUDIO_DIR / name).unlink()
                except OSError:
                    pass


def update_conversation_event_status(event_id, status, error=None):
    with CONVERSATION_LOCK:
        state = conversation_state()
        for record in state["messages"]:
            if record.get("event_id") == event_id and record.get("speaker_id") == "user":
                record["status"] = status
                record["status_updated_at"] = now()
                if error:
                    record["error"] = str(error)[:160]
                elif "error" in record:
                    record.pop("error", None)
        state["updated_at"] = now()
        write_json(CONVERSATION_FILE, state)


def update_director_event_status(event_id, status, error=None):
    with INPUTS_LOCK:
        state = read_json(INPUTS_FILE, {"schema_version": 1, "events": []})
        events = state.get("events", []) if isinstance(state, dict) else []
        for event in events:
            if event.get("event_id") == event_id:
                event["status"] = status
                event["status_updated_at"] = now()
                if error:
                    event["error"] = str(error)[:160]
                elif "error" in event:
                    event.pop("error", None)
        state["schema_version"] = 1
        state["events"] = events[-MAX_PENDING_EVENTS:]
        write_json(INPUTS_FILE, state)
    update_conversation_event_status(event_id, status, error)


def take_next_pending_event():
    with INPUTS_LOCK:
        state = read_json(INPUTS_FILE, {"schema_version": 1, "events": []})
        if not isinstance(state, dict) or not isinstance(state.get("events"), list):
            state = {"schema_version": 1, "events": []}
        for event in state["events"]:
            if isinstance(event, dict) and event.get("status") == "pending":
                event["status"] = "processing"
                event["processing_started_at"] = now()
                write_json(INPUTS_FILE, state)
                update_conversation_event_status(event.get("event_id"), "processing")
                return dict(event)
        return None


def select_director_host_order(cue):
    role_ids = list(PREVIEW_HOSTS)
    lowered = str(cue or "").lower()
    mentioned = [
        (lowered.find(host["name"].lower()), role)
        for role, host in PREVIEW_HOSTS.items()
        if lowered.find(host["name"].lower()) >= 0
    ]
    if mentioned:
        first = min(mentioned, key=lambda item: item[0])[1]
        reason = "direct_mention"
    else:
        lenses = {
            "freya": {
                "culture", "creative", "artist", "art", "identity", "audience",
                "character", "tradition", "design", "experience", "story"
            },
            "silmeria": {
                "practical", "cost", "budget", "plan", "queue", "layout",
                "schedule", "space", "weather", "staff", "maintenance", "operate"
            },
            "lenneth": {
                "people", "community", "family", "resident", "access", "accessible",
                "heritage", "child", "noise", "affordable", "include", "welcome"
            }
        }
        words = set(re.findall(r"[a-z]+", lowered))
        scores = {
            role: len(words.intersection(terms))
            for role, terms in lenses.items()
        }
        highest = max(scores.values()) if scores else 0
        if highest:
            first = max(role_ids, key=lambda role: (scores[role], -role_ids.index(role)))
            reason = "cue_relevance"
        else:
            with CONVERSATION_LOCK:
                state = conversation_state()
                index = int(state.get("next_host_index", 0)) % len(role_ids)
                first = role_ids[index]
                state["next_host_index"] = (index + 1) % len(role_ids)
                state["updated_at"] = now()
                write_json(CONVERSATION_FILE, state)
            reason = "balanced_rotation"

    start_index = role_ids.index(first)
    ordered = role_ids[start_index:] + role_ids[:start_index]
    return ordered, reason


def build_trio_system_prompt(role, episode):
    host = PREVIEW_HOSTS[role]
    title = str(episode.get("title") or "Open conversation").strip()
    notes = str(episode.get("context") or "").strip()
    shared = (
        "You are one of three independent co-hosts on a relaxed, thoughtful podcast. "
        "Speak only in natural, contemporary English. This is a real conversation between friends, "
        "not three speeches, a panel report or a meeting. Write for the ear, not the page: use "
        "contractions, clear everyday words, short clauses and simple punctuation. Lead with the "
        "actual reaction or point; skip the warm-up. Make one fresh contribution, usually in one or "
        "two short spoken sentences. Around 25–40 words is a loose pacing guide, never a limit. "
        "Build on one specific detail from the previous speaker instead of paraphrasing or recapping "
        "their whole point. Vary openings and sentence rhythm; do not repeatedly start with 'If...', "
        "'That makes me think...', 'It sounds like...' or 'I wonder if...'. A question is welcome "
        "only when there is something genuine to ask, not as an automatic ending. Keep each sentence "
        "easy to say aloud in one breath and stop when the thought has landed. Avoid filler, repeated "
        "ideas, long chains of clauses, abstract or consultant-style wording, unnecessary jargon, "
        "invented compound terms, decorative metaphors and over-explaining. Disagree warmly when you "
        "mean it; do not automatically agree or praise. There is no requirement to fill airtime. "
        "Do not use speaker labels, markdown, bullet points, stage directions or quotation marks. "
        "Output only speech. Episode notes are the factual boundary: never invent names, figures, "
        "plans, budgets, causes, outcomes, community consensus or firsthand experiences. Do not "
        "assume how residents feel or behave. Mark an interpretation as your own possibility and "
        "state important unknowns plainly."
    )
    role_prompt = (
        "You are speaking as " + host["name"] + ". "
        + AUDITION_HOST_GUIDANCE[role]
        + " Keep this delivery recognisably yours while sounding like part of the same relaxed show. "
        "These are temporary audition role lenses, not final approved persona cards."
    )
    episode_prompt = (
        "Episode title: " + title + "\n"
        "Episode notes: " + (notes if notes else "No additional research notes have been supplied.")
    )
    return shared + "\n\n" + episode_prompt + "\n\n" + role_prompt


def sanitize_trio_speech(text):
    """Remove speech-inappropriate Markdown without changing the wording."""
    reply = str(text or "").strip()
    reply = re.sub(
        r"^(?:Freya|Silmeria|Lenneth)\s*:\s*",
        "",
        reply,
        flags=re.IGNORECASE
    )
    reply = re.sub(r"\*\*(.*?)\*\*", r"\1", reply)
    reply = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", reply)
    reply = re.sub(r"`([^`]+)`", r"\1", reply)
    reply = re.sub(r"\s+", " ", reply).strip()
    return reply


def build_audience_event_instruction(event):
    event_type = str(event.get("event_type") or "audience_question")
    name = str(event.get("display_name") or "").strip()
    amount = str(event.get("amount") or "").strip()
    viewer_count = event.get("viewer_count")
    if event_type in ("donation", "superchat"):
        details = (" from " + name) if name else ""
        if amount:
            details += " (" + amount + ")"
        return (
            "This is a live " + event_type.upper() + " event" + details + ". "
            "Thank the supporter briefly and warmly. If their message contains a question, "
            "respond to it; then return naturally to the episode. Do not invent a message or amount."
        )
    if event_type == "raid":
        details = (" from " + name) if name else ""
        if isinstance(viewer_count, int) and viewer_count > 0:
            details += " bringing " + str(viewer_count) + " viewers"
        return (
            "A live RAID has just arrived" + details + ". Welcome the incoming audience warmly, "
            "avoid inventing its source or viewer count, then reconnect to the episode."
        )
    return "This is an audience question or chat message. Respond directly, then let the conversation continue."


def build_shared_history_messages(records):
    messages = []
    for record in records:
        if record.get("speaker_id") == "user":
            event_type = str(record.get("event_type") or "audience_question")
            prefix = "Audience " + event_type.replace("_", " ") + ": "
            if event_type == "audience_question":
                prefix = "Listener cue: "
            messages.append({
                "role": "user",
                "content": prefix + str(record.get("content") or "")
            })
        else:
            # The name is metadata for the following assistant utterance; the utterance
            # itself remains unlabelled, matching natural spoken dialogue.
            messages.append({
                "role": "user",
                "content": "The following co-host contribution was spoken by "
                + str(record.get("speaker_name") or "a co-host") + "."
            })
            messages.append({
                "role": "assistant",
                "content": str(record.get("content") or "")
            })
    return messages


def run_director_exchange(event):
    """Generate speech in host order while looking one text turn ahead.

    Gemma uses the GPU and Pocket TTS uses the CPU. Starting the next TTS job
    only after the previous full WAV is ready lets the next model call overlap
    the current CPU synthesis without concurrent TTS requests or GPU model copies.
    """
    if not MODEL_OPERATION_LOCK.acquire(timeout=60):
        raise RuntimeError("model_operation_busy")
    generated = []
    pending_turn = None
    try:
        if TRIO_STOP_EVENT.is_set():
            return {"status": "interrupted", "generated_turns": 0}
        state = inference_state()
        if state.get("provider") != "ollama" or state.get("status") == "unavailable":
            raise RuntimeError("inference_unavailable")
        if state.get("loaded_models") != [INFERENCE_MODEL]:
            if state.get("loaded_models"):
                unload_inference_models()
            load_inference_model(INFERENCE_MODEL)
        if tts_state().get("status") != "ready":
            raise RuntimeError("tts_unavailable")

        episode = topic()
        history = conversation_records()[-MAX_SHARED_HISTORY_RECORDS:]
        messages = build_shared_history_messages(history)
        is_continuation = event.get("event_type") == "show_continuation"
        candidates, selection_reason = select_director_host_order(
            "" if is_continuation else event.get("content", "")
        )
        previous_speaker = next(
            (item.get("speaker_name") for item in reversed(history)
             if item.get("speaker_id") in PREVIEW_HOSTS),
            None
        )

        def generate_candidate(index, role):
            host_name = PREVIEW_HOSTS[role]["name"]
            if index == 0 and is_continuation:
                instruction = (
                    "Continue the live podcast as " + host_name + ". Pick up a specific idea from the "
                    "most recent co-host turn and move the topic forward with one fresh, grounded thought. "
                    "Do not restart, recap, or announce the topic. Leave a natural opening for a co-host."
                )
            elif index == 0:
                instruction = (
                    "Open this audience exchange as " + host_name + ". " +
                    build_audience_event_instruction(event) + " Respond naturally and make one useful "
                    "point that gives a co-host something to react to."
                )
            else:
                instruction = (
                    "Your turn as " + host_name + ". React to the actual conversation so far, especially "
                    "the last co-host's point. Add a distinct perspective, a useful follow-up, or a warm "
                    "counterpoint; do not repeat or merely praise what was said. "
                    "The previous co-host was " + str(previous_speaker or "another host") + "."
                )
            instruction += (
                " If you genuinely have nothing new or useful to add, output exactly [[PASS]] and nothing else. "
                "Do not speak just because you were invited."
            )
            reused_current_user = bool(messages and messages[-1].get("role") == "user")
            original_user_content = None
            if reused_current_user:
                original_user_content = messages[-1].get("content", "")
                messages[-1]["content"] = original_user_content + "\n\n" + instruction
            else:
                messages.append({"role": "user", "content": instruction})
            payload = {
                "model": INFERENCE_MODEL,
                "messages": [
                    {"role": "system", "content": build_trio_system_prompt(role, episode)}
                ] + messages,
                "stream": False,
                "think": False,
                "keep_alive": "5m",
                "options": {
                    "temperature": 0.82,
                    "top_p": 0.9,
                    "repeat_penalty": 1.05,
                    "num_ctx": MODEL_LAB_CONTEXT,
                    "num_batch": MODEL_LAB_BATCH,
                    "num_predict": TRIO_OUTPUT_TOKENS
                }
            }
            started = time.monotonic()
            try:
                result = ollama_request("/api/chat", payload, timeout=240)
            finally:
                if reused_current_user:
                    messages[-1]["content"] = original_user_content
                else:
                    messages.pop()
            wall_seconds = time.monotonic() - started
            message = result.get("message", {}) if isinstance(result, dict) else {}
            response_text = message.get("content", "") if isinstance(message, dict) else ""
            if not isinstance(response_text, str) or not response_text.strip():
                raise RuntimeError("model_returned_no_text")
            reply = response_text.strip()
            if reply.upper() in {"[[PASS]]", "[PASS]", "PASS"}:
                return None
            reply = sanitize_trio_speech(reply)
            if not reply:
                return None
            return {
                "role": role,
                "host_name": host_name,
                "reply": reply,
                "result": result,
                "wall_seconds": wall_seconds,
                "text_completed_at": time.monotonic(),
                "candidate_index": index + 1
            }

        def finish_pending_turn(tts_executor):
            nonlocal pending_turn
            if pending_turn is None:
                return None
            candidate = pending_turn
            pending_turn = None
            audio, tts_metrics = candidate["tts_future"].result()
            tts_metrics["text_to_audio_ready_ms"] = round(
                max(0.0, time.monotonic() - candidate["text_completed_at"]) * 1000
            )
            if TRIO_STOP_EVENT.is_set():
                return None

            turn_id = uuid.uuid4().hex
            AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            audio_path = AUDIO_DIR / (turn_id + ".wav")
            temporary = audio_path.with_suffix(".wav.tmp")
            temporary.write_bytes(audio)
            os.replace(temporary, audio_path)

            result = candidate["result"]
            prompt_tokens = int(result.get("prompt_eval_count") or 0)
            output_tokens = int(result.get("eval_count") or 0)
            generation_seconds = float(result.get("eval_duration") or 0) / 1_000_000_000
            inference_metrics = {
                "model": INFERENCE_MODEL,
                "wall_seconds": round(candidate["wall_seconds"], 2),
                "generation_seconds": round(generation_seconds, 2),
                "tokens_per_second": round(
                    output_tokens / generation_seconds if generation_seconds else 0, 2
                ),
                "prompt_tokens": prompt_tokens,
                "output_tokens": output_tokens
            }
            role = candidate["role"]
            record = {
                "schema_version": 1,
                "turn_id": turn_id,
                "event_id": event.get("event_id"),
                "speaker_id": role,
                "speaker_name": candidate["host_name"],
                "content": candidate["reply"],
                "created_at": now(),
                "audio_url": "/api/preview/audio/" + turn_id + ".wav",
                "audio_file": audio_path.name,
                "voice": tts_metrics.get("voice", PREVIEW_HOSTS[role]["voice"]),
                "tts": tts_metrics,
                "inference": inference_metrics,
                "trio_turn": True,
                "preview": False,
                "director": {
                    "selection_reason": selection_reason,
                    "candidate_index": candidate["candidate_index"],
                    "audio_prepared_with_lookahead": True
                }
            }
            save_conversation_message(record)
            generated.append(record)
            return record

        with ThreadPoolExecutor(max_workers=1, thread_name_prefix="valkyrie-tts") as tts_executor:
            for index, role in enumerate(candidates[:MAX_HOST_TURNS_PER_EVENT]):
                if TRIO_STOP_EVENT.is_set():
                    finish_pending_turn(tts_executor)
                    return {"status": "interrupted", "generated_turns": len(generated)}

                # Do not spend another inference turn when an audience event is
                # already waiting. Finish the current prepared utterance first.
                if pending_turn is not None and pending_inputs():
                    finish_pending_turn(tts_executor)
                    return {
                        "status": "yield_to_audience",
                        "generated_turns": len(generated),
                        "turn_ids": [item["turn_id"] for item in generated]
                    }

                try:
                    candidate = generate_candidate(index, role)
                except Exception:
                    # Preserve a completed prior utterance if the look-ahead
                    # model request fails; the worker will surface the failure.
                    finish_pending_turn(tts_executor)
                    raise

                if TRIO_STOP_EVENT.is_set():
                    finish_pending_turn(tts_executor)
                    return {"status": "interrupted", "generated_turns": len(generated)}
                if candidate is None:
                    continue

                if pending_turn is not None:
                    finish_pending_turn(tts_executor)
                    if TRIO_STOP_EVENT.is_set():
                        return {"status": "interrupted", "generated_turns": len(generated)}
                    if pending_inputs():
                        # The newly generated text is intentionally discarded:
                        # it has not been spoken or committed to the transcript.
                        return {
                            "status": "yield_to_audience",
                            "generated_turns": len(generated),
                            "turn_ids": [item["turn_id"] for item in generated]
                        }

                messages.append({"role": "assistant", "content": candidate["reply"]})
                previous_speaker = candidate["host_name"]
                candidate["tts_future"] = tts_executor.submit(
                    synthesize_preview_audio,
                    candidate["role"],
                    candidate["reply"],
                    text_completed_at=candidate["text_completed_at"]
                )
                pending_turn = candidate

            if pending_turn is not None:
                finish_pending_turn(tts_executor)
            if TRIO_STOP_EVENT.is_set():
                return {"status": "interrupted", "generated_turns": len(generated)}
            if pending_inputs():
                return {
                    "status": "yield_to_audience",
                    "generated_turns": len(generated),
                    "turn_ids": [item["turn_id"] for item in generated]
                }

        return {
            "status": "complete",
            "generated_turns": len(generated),
            "turn_ids": [record["turn_id"] for record in generated]
        }
    finally:
        MODEL_OPERATION_LOCK.release()


def director_worker_loop():
    global TRIO_THREAD
    try:
        while not TRIO_STOP_EVENT.is_set():
            event = take_next_pending_event()
            is_continuation = False
            if not event:
                episode = topic()
                if not (str(episode.get("title") or "").strip()
                        or str(episode.get("context") or "").strip()):
                    TRIO_STOP_EVENT.wait(0.4)
                    continue
                event = {
                    "event_type": "show_continuation",
                    "event_id": None,
                    "speaker_id": "director",
                    "speaker_name": "Director",
                    "content": "Continue the saved episode topic as an ongoing podcast conversation."
                }
                is_continuation = True
            try:
                result = run_director_exchange(event)
                if not is_continuation:
                    status = "interrupted" if (
                        result.get("status") == "interrupted" or TRIO_STOP_EVENT.is_set()
                    ) else "consumed"
                    update_director_event_status(event["event_id"], status)
            except Exception as exc:
                if not is_continuation:
                    update_director_event_status(
                        event["event_id"], "failed", type(exc).__name__ + ": " + str(exc)
                    )
                else:
                    # A transient inference or TTS failure should not create a tight retry loop.
                    TRIO_STOP_EVENT.wait(1.5)
    finally:
        state = runtime()
        state.update({
            "trio_running": False,
            "director_running": False,
            "stop_latched": True,
            "updated_at": now()
        })
        save_runtime_state(state)
        with TRIO_THREAD_LOCK:
            if TRIO_THREAD is threading.current_thread():
                TRIO_THREAD = None


def start_trio_runtime():
    global TRIO_THREAD
    with TRIO_THREAD_LOCK:
        if TRIO_THREAD is not None and TRIO_THREAD.is_alive():
            if not TRIO_STOP_EVENT.is_set():
                return {"started": False, "already_running": True, "runtime": runtime()}
            raise RuntimeError("trio_stopping")
        TRIO_STOP_EVENT.clear()
        state = runtime()
        state.update({
            "trio_running": True,
            "director_running": True,
            "stop_latched": False,
            "updated_at": now()
        })
        save_runtime_state(state)
        TRIO_THREAD = threading.Thread(
            target=director_worker_loop,
            name="valkyrie-trio-director",
            daemon=True
        )
        TRIO_THREAD.start()
        return {"started": True, "already_running": False, "runtime": state}


def stop_trio_runtime():
    TRIO_STOP_EVENT.set()
    state = runtime()
    state.update({
        "trio_running": False,
        "director_running": False,
        "stop_latched": True,
        "updated_at": now()
    })
    save_runtime_state(state)
    preview_stop_queued = False
    if DEV_ADAPTER_ENABLED:
        try:
            DEV_UI.enqueue("stop", None)
            preview_stop_queued = True
        except (PermissionError, RuntimeError, ValueError):
            preview_stop_queued = False
    return {
        "ok": True,
        "runtime": state,
        "preview_stop_queued": preview_stop_queued
    }


def recover_processing_events():
    with INPUTS_LOCK:
        state = read_json(INPUTS_FILE, {"schema_version": 1, "events": []})
        if not isinstance(state, dict) or not isinstance(state.get("events"), list):
            return
        changed = False
        for event in state["events"]:
            if isinstance(event, dict) and event.get("status") == "processing":
                event["status"] = "pending"
                event.pop("processing_started_at", None)
                changed = True
        if changed:
            write_json(INPUTS_FILE, state)

def generate_live_preview_reply(prompt):
    if not MODEL_OPERATION_LOCK.acquire(blocking=False):
        raise RuntimeError("model_operation_busy")
    try:
        state = inference_state()
        if state.get("provider") != "ollama" or state.get("status") == "unavailable":
            raise RuntimeError("inference_unavailable")
        if state.get("loaded_models") != [INFERENCE_MODEL]:
            load_inference_model(INFERENCE_MODEL)

        episode = topic()
        system_prompt = (
            "You are one co-host on a relaxed, lively conversational show. "
            "Speak only in natural, contemporary English. Write for the ear, not the page: "
            "use contractions, everyday words, short clauses and simple punctuation. "
            "Lead with the point; skip filler openings and do not repeat the cue back. "
            "Make one clear contribution in one or two concise spoken sentences, and stop "
            "when the thought has landed. Keep the phrasing easy to say in one breath. "
            "Avoid jargon, abstract wording, ellipses, long explanations and generic assistant "
            "phrases. Sound like a perceptive friend, not a presenter reading a report. "
            "Do not use role labels, markdown, bullet lists, stage directions or invented "
            "personal experiences. Do not invent facts, statistics, decisions or research "
            "that were not supplied. This is a single-turn audio preview, not the live "
            "Trio/Director runtime."
        )
        user_content = prompt
        title = str(episode.get("title") or "").strip()
        context = str(episode.get("context") or "").strip()
        if title or context:
            user_content = (
                "Episode topic: " + (title or "Untitled") + "\n"
                "Episode notes: " + (context or "No additional notes supplied.") + "\n\n"
                "Conversation cue: " + prompt
            )
        payload = {
            "model": INFERENCE_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            "stream": False,
            "think": False,
            "keep_alive": "5m",
            "options": {
                "temperature": 0.8,
                "top_p": 0.9,
                "repeat_penalty": 1.05,
                "num_ctx": MODEL_LAB_CONTEXT,
                "num_batch": MODEL_LAB_BATCH,
                "num_predict": MODEL_LAB_OUTPUT
            }
        }
        started = time.monotonic()
        result = ollama_request("/api/chat", payload, timeout=240)
        wall_seconds = time.monotonic() - started
        message = result.get("message", {}) if isinstance(result, dict) else {}
        output_text = message.get("content", "") if isinstance(message, dict) else ""
        if not isinstance(output_text, str) or not output_text.strip():
            raise RuntimeError("model_returned_no_text")

        final_state = inference_state()
        if final_state.get("loaded_models") != [INFERENCE_MODEL]:
            raise RuntimeError("inference_model_state_unexpected")
        prompt_tokens = int(result.get("prompt_eval_count") or 0)
        output_tokens = int(result.get("eval_count") or 0)
        generation_seconds = float(result.get("eval_duration") or 0) / 1_000_000_000
        return output_text.strip(), {
            "model": INFERENCE_MODEL,
            "wall_seconds": round(wall_seconds, 2),
            "generation_seconds": round(generation_seconds, 2),
            "tokens_per_second": round(
                output_tokens / generation_seconds if generation_seconds > 0 else 0, 2
            ),
            "prompt_tokens": prompt_tokens,
            "output_tokens": output_tokens
        }
    finally:
        MODEL_OPERATION_LOCK.release()


def synthesize_preview_audio(role, text, text_completed_at=None):
    if not TTS_URL:
        raise RuntimeError("tts_not_configured")
    body = json.dumps({"role": role, "text": text}, ensure_ascii=False).encode("utf-8")
    request = Request(
        TTS_URL + "/synthesize",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        tts_started_at = time.monotonic()
        with urlopen(request, timeout=180) as response:
            audio = response.read()
            metrics = {
                "engine": response.headers.get("X-TTS-Engine", "pocket-tts"),
                "voice": response.headers.get("X-TTS-Voice", ""),
                "processing": response.headers.get("X-TTS-Processing", ""),
                "sample_rate": int(response.headers.get("X-TTS-Sample-Rate", "24000")),
                "first_audio_ms": int(response.headers.get("X-TTS-First-Audio-Ms", "0")),
                "generation_ms": int(response.headers.get("X-TTS-Generation-Ms", "0")),
                "duration_ms": int(response.headers.get("X-TTS-Duration-Ms", "0")),
                "real_time_factor": float(response.headers.get("X-TTS-Real-Time-Factor", "0"))
            }
            if text_completed_at is not None:
                metrics["text_to_tts_ms"] = round(
                    max(0.0, tts_started_at - text_completed_at) * 1000
                )
    except HTTPError as exc:
        raise RuntimeError("tts_request_rejected") from exc
    except URLError as exc:
        raise RuntimeError("tts_service_unavailable") from exc
    if len(audio) < 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise RuntimeError("tts_invalid_audio")
    return audio, metrics


def load_inference_model(model):
    if model not in MODEL_LAB_MODELS:
        raise ValueError("model_not_allowed")
    available = ollama_request("/api/tags").get("models", [])
    available_names = {item.get("name") for item in available if item.get("name")}
    if model not in available_names:
        raise RuntimeError("model_not_downloaded")

    loaded = ollama_request("/api/ps").get("models", [])
    loaded_names = [item.get("name") for item in loaded if item.get("name")]
    for loaded_name in loaded_names:
        if loaded_name != model:
            ollama_request("/api/generate", {
                "model": loaded_name, "prompt": "", "stream": False, "keep_alive": 0
            }, timeout=60)

    ollama_request("/api/generate", {
        "model": model, "prompt": "", "stream": False, "keep_alive": "5m"
    }, timeout=240)
    state = inference_state()
    if model not in state.get("loaded_models", []):
        raise RuntimeError("model_load_not_confirmed")
    return state


def unload_inference_models():
    loaded = ollama_request("/api/ps").get("models", [])
    loaded_names = [item.get("name") for item in loaded if item.get("name")]
    for loaded_name in loaded_names:
        ollama_request("/api/generate", {
            "model": loaded_name, "prompt": "", "stream": False, "keep_alive": 0
        }, timeout=60)
    state = inference_state()
    if state.get("provider") != "ollama" or state.get("status") == "unavailable":
        raise RuntimeError("model_unload_verification_unavailable")
    if state.get("loaded_models"):
        raise RuntimeError("model_unload_not_confirmed")
    return state


def run_model_lab_exclusive_test(model, prompt, reference_excerpt):
    state = inference_state()
    if state.get("provider") != "ollama" or state.get("status") == "unavailable":
        raise RuntimeError("inference_state_unavailable")
    if state.get("loaded_models"):
        unload_inference_models()

    try:
        return run_model_lab_test(model, prompt, reference_excerpt)
    finally:
        final_state = inference_state()
        if final_state.get("provider") != "ollama" or final_state.get("status") == "unavailable":
            raise RuntimeError("model_lab_unload_verification_unavailable")
        if final_state.get("loaded_models"):
            unload_inference_models()


def topic():
    return read_json(TOPIC_FILE, {"schema_version": 1, "title": "", "context": "", "updated_at": None})


def runtime():
    return read_json(RUNTIME_FILE, {
        "schema_version": 1,
        "trio_running": False,
        "director_running": False,
        "stop_latched": True,
        "updated_at": None
    })


def save_runtime_state(state):
    # Stop requests and the worker's finalizer may write concurrently.
    # Serialize replacement of runtime.json's shared temporary file.
    with RUNTIME_LOCK:
        write_json(RUNTIME_FILE, state)


def run_model_lab_test(model, prompt, reference_excerpt):
    system_prompt = (
        "You are a co-host on a relaxed, lively conversational show. "
        "Speak in natural, fluent, grammatically correct spoken English. "
        "Keep every reply to one or two short sentences unless the user asks for more. "
        "Sound like you are talking with friends, not presenting a report. "
        "React directly, be concise, and avoid generic assistant phrases, disclaimers, "
        "bullet lists, or explanations of your process. Use supplied research notes only "
        "as background and never invent details that are not in them."
    )
    user_content = prompt
    if reference_excerpt:
        user_content = (
            "Background notes supplied for this episode:\n"
            + reference_excerpt
            + "\n\nQuestion or conversational cue:\n"
            + prompt
        )

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        "stream": False,
        "think": False,
        "keep_alive": 0,
        "options": {
            "temperature": 0.8,
            "top_p": 0.9,
            "repeat_penalty": 1.05,
            "num_ctx": MODEL_LAB_CONTEXT,
            "num_batch": MODEL_LAB_BATCH,
            "num_predict": MODEL_LAB_OUTPUT
        }
    }

    started = time.monotonic()
    result = ollama_request("/api/chat", payload, timeout=240)
    wall_seconds = time.monotonic() - started
    message = result.get("message", {}) if isinstance(result, dict) else {}
    output_text = message.get("content", "") if isinstance(message, dict) else ""
    if not isinstance(output_text, str) or not output_text.strip():
        raise RuntimeError("model_returned_no_text")

    prompt_tokens = int(result.get("prompt_eval_count") or 0)
    output_tokens = int(result.get("eval_count") or 0)
    load_seconds = float(result.get("load_duration") or 0) / 1_000_000_000
    generation_seconds = float(result.get("eval_duration") or 0) / 1_000_000_000
    tokens_per_second = (
        output_tokens / generation_seconds if generation_seconds > 0 else 0
    )
    return {
        "schema_version": 1,
        "run_id": uuid.uuid4().hex,
        "created_at": now(),
        "model": model,
        "model_label": MODEL_LAB_MODELS[model],
        "prompt": prompt,
        "reference_excerpt": reference_excerpt,
        "response": output_text.strip(),
        "metrics": {
            "context_tokens": MODEL_LAB_CONTEXT,
            "batch_tokens": MODEL_LAB_BATCH,
            "prompt_tokens": prompt_tokens,
            "output_tokens": output_tokens,
            "load_seconds": round(load_seconds, 2),
            "generation_seconds": round(generation_seconds, 2),
            "wall_seconds": round(wall_seconds, 2),
            "tokens_per_second": round(tokens_per_second, 2)
        }
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "ValkyrieHotlineHarness/0.5"

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_request_json(self, max_bytes):
        length = int(self.headers.get("Content-Length", "0"))
        if length < 0 or length > max_bytes:
            raise OverflowError("payload_too_large")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            return self.send_json(200, {"ok": True, "service": "personality-harness"})
        if path == "/api/topic":
            return self.send_json(200, topic())
        if path == "/api/conversation":
            state = runtime()
            return self.send_json(200, {
                "schema_version": 1,
                "connected": bool(state.get("trio_running")),
                "status": "conversation_core_running" if state.get("trio_running") else "conversation_core_stopped",
                "trio_status": "running" if state.get("trio_running") else "stopped",
                "director_status": "running" if state.get("director_running") else "stopped",
                "messages": public_all_messages(),
                "pending_inputs": pending_inputs()
            })
        if path == "/api/models":
            state = inference_state()
            return self.send_json(200, {
                "schema_version": 1,
                "provider": state["provider"],
                "status": state["status"],
                "available_models": state["available_models"],
                "loaded_models": state["loaded_models"],
                "configured_model": state["configured_model"]
            })
        if path == "/api/lab/results":
            return self.send_json(200, {
                "schema_version": 1,
                "records": model_lab_records()
            })
        if path == "/api/dev/ui/state":
            if not DEV_ADAPTER_ENABLED:
                return self.send_json(404, {"error": "development_adapter_disabled"})
            return self.send_json(200, {
                **DEV_UI.snapshot(),
                "transcript": public_all_messages()
            })
        if path == "/api/dev/ui/command":
            if not DEV_ADAPTER_ENABLED:
                return self.send_json(404, {"error": "development_adapter_disabled"})
            query = urlparse(self.path).query
            from urllib.parse import parse_qs
            client_id = (parse_qs(query).get("client_id") or [""])[0]
            try:
                return self.send_json(200, DEV_UI.poll(client_id))
            except PermissionError as exc:
                return self.send_json(403, {"error": str(exc)})
            except ValueError as exc:
                return self.send_json(400, {"error": str(exc)})
        if path.startswith("/api/preview/audio/") and path.endswith(".wav"):
            audio_id = path.rsplit("/", 1)[-1][:-4]
            if len(audio_id) != 32 or any(ch not in "0123456789abcdef" for ch in audio_id):
                return self.send_json(404, {"error": "not_found"})
            audio_path = AUDIO_DIR / (audio_id + ".wav")
            try:
                audio = audio_path.read_bytes()
            except OSError:
                return self.send_json(404, {"error": "not_found"})
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(audio)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return self.wfile.write(audio)
        if path == "/api/status":
            state = runtime()
            return self.send_json(200, {
                "schema_version": 1,
                "service": "ready",
                "trio": "stopped" if not state["trio_running"] else "running",
                "director": "stopped" if not state["director_running"] else "running",
                "stop_latched": state["stop_latched"],
                "inference": inference_state(),
                "tts": tts_state(),
                "topic": topic()
            })
        if path in ("/", "/index.html"):
            body = (WEB / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        return self.send_json(404, {"error": "not_found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/topic":
            try:
                data = self.read_request_json(65536)
                title = str(data.get("title", "")).strip()
                context = str(data.get("context", "")).strip()
                if len(title) > 200 or len(context) > 5000:
                    return self.send_json(400, {"error": "topic_too_long"})
                saved = {
                    "schema_version": 1,
                    "title": title,
                    "context": context,
                    "updated_at": now()
                }
                write_json(TOPIC_FILE, saved)
                return self.send_json(200, {"ok": True, "topic": saved})
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError):
                return self.send_json(400, {"error": "invalid_json"})

        if path == "/api/director/input":
            try:
                data = self.read_request_json(8192)
                if not isinstance(data, dict):
                    return self.send_json(400, {"error": "invalid_json"})
                message = data.get("message", "")
                if not isinstance(message, str):
                    return self.send_json(400, {"error": "message_must_be_text"})
                message = message.strip()
                event_type = data.get("event_type", "audience_question")
                if event_type not in ("audience_question", "donation", "superchat", "raid"):
                    return self.send_json(400, {"error": "unsupported_audience_event"})
                display_name = data.get("display_name", "")
                amount = data.get("amount", "")
                viewer_count = data.get("viewer_count")
                source = data.get("source", "webui")
                if not isinstance(display_name, str) or len(display_name) > 80:
                    return self.send_json(400, {"error": "invalid_display_name"})
                if not isinstance(amount, str) or len(amount) > 40:
                    return self.send_json(400, {"error": "invalid_amount"})
                if viewer_count is not None and (
                    not isinstance(viewer_count, int) or isinstance(viewer_count, bool)
                    or viewer_count < 0 or viewer_count > 1_000_000
                ):
                    return self.send_json(400, {"error": "invalid_viewer_count"})
                if not isinstance(source, str) or len(source) > 40:
                    return self.send_json(400, {"error": "invalid_event_source"})
                if not message and event_type == "audience_question":
                    return self.send_json(400, {"error": "message_required"})
                if not message:
                    message = {
                        "donation": "A viewer has sent a donation.",
                        "superchat": "A viewer has sent a superchat.",
                        "raid": "A raid has arrived for the live show."
                    }[event_type]
                if len(message) > MAX_INPUT_LENGTH:
                    return self.send_json(400, {
                        "error": "message_too_long",
                        "max_length": MAX_INPUT_LENGTH
                    })

                speaker_name = display_name.strip() or (
                    "You" if source == "webui" else "Audience"
                )
                event = {
                    "schema_version": 1,
                    "event_id": uuid.uuid4().hex,
                    "event_type": event_type,
                    "source": source,
                    "speaker_id": "user",
                    "speaker_name": speaker_name,
                    "display_name": display_name.strip(),
                    "amount": amount.strip(),
                    "viewer_count": viewer_count,
                    "content": message,
                    "created_at": now(),
                    "status": "pending"
                }
                with INPUTS_LOCK:
                    state = read_json(INPUTS_FILE, {"schema_version": 1, "events": []})
                    if not isinstance(state, dict) or not isinstance(state.get("events"), list):
                        state = {"schema_version": 1, "events": []}
                    state["schema_version"] = 1
                    state["events"].append(event)
                    state["events"] = state["events"][-MAX_PENDING_EVENTS:]
                    write_json(INPUTS_FILE, state)
                    # Persist the transcript entry before releasing the inbox lock;
                    # the worker cannot claim this event until both records exist.
                    save_conversation_message({
                        "schema_version": 1,
                        "turn_id": event["event_id"],
                        "event_id": event["event_id"],
                        "speaker_id": "user",
                        "speaker_name": speaker_name,
                        "event_type": event_type,
                        "display_name": display_name.strip(),
                        "amount": amount.strip(),
                        "viewer_count": viewer_count,
                        "content": message,
                        "created_at": event["created_at"],
                        "status": "pending",
                        "trio_turn": False,
                        "preview": False
                    })

                director_state = runtime()
                return self.send_json(202, {
                    "ok": True,
                    "event": event,
                    "delivery": "queued",
                    "director_status": "running" if director_state["director_running"] else "stopped",
                    "message": "Input queued. Start Trio to have the Director route it to the hosts."
                })
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError):
                return self.send_json(400, {"error": "invalid_json"})

        if path == "/api/models/load":
            try:
                data = self.read_request_json(2048)
                if not isinstance(data, dict):
                    return self.send_json(400, {"error": "invalid_json"})
                model = data.get("model", INFERENCE_MODEL)
                if not isinstance(model, str) or not model:
                    return self.send_json(400, {"error": "model_required"})
                if model not in MODEL_LAB_MODELS:
                    return self.send_json(400, {"error": "model_not_allowed"})
                if not MODEL_OPERATION_LOCK.acquire(blocking=False):
                    return self.send_json(409, {
                        "error": "model_operation_busy",
                        "message": "Another model operation is already running."
                    })
                try:
                    state = load_inference_model(model)
                    return self.send_json(200, {
                        "ok": True, "loaded_model": model, "inference": state
                    })
                except RuntimeError as exc:
                    code = str(exc)
                    status = 409 if code == "model_not_downloaded" else 502
                    return self.send_json(status, {
                        "error": code, "message": code.replace("_", " ")
                    })
                except Exception as exc:
                    return self.send_json(502, {
                        "error": "model_load_failed", "message": type(exc).__name__
                    })
                finally:
                    MODEL_OPERATION_LOCK.release()
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError):
                return self.send_json(400, {"error": "invalid_json"})

        if path == "/api/models/unload":
            try:
                self.read_request_json(2048)
                if not MODEL_OPERATION_LOCK.acquire(blocking=False):
                    return self.send_json(409, {
                        "error": "model_operation_busy",
                        "message": "Another model operation is already running."
                    })
                try:
                    state = unload_inference_models()
                    return self.send_json(200, {"ok": True, "inference": state})
                except Exception as exc:
                    return self.send_json(502, {
                        "error": "model_unload_failed", "message": type(exc).__name__
                    })
                finally:
                    MODEL_OPERATION_LOCK.release()
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError):
                return self.send_json(400, {"error": "invalid_json"})

        if path == "/api/dev/ui/connect":
            if not DEV_ADAPTER_ENABLED:
                return self.send_json(404, {"error": "development_adapter_disabled"})
            try:
                self.read_request_json(1024)
                return self.send_json(200, DEV_UI.connect())
            except (ValueError, UnicodeDecodeError):
                return self.send_json(400, {"error": "invalid_json"})

        if path == "/api/dev/ui/control":
            if not DEV_ADAPTER_ENABLED:
                return self.send_json(404, {"error": "development_adapter_disabled"})
            try:
                data = self.read_request_json(2048)
                action = data.get("action") if isinstance(data, dict) else None
                turn_id = data.get("turn_id") if isinstance(data, dict) else None
                if action in ("play", "caption_show"):
                    audio_records = preview_turn_records() + conversation_records()
                    record = next(
                        (item for item in audio_records
                         if item.get("turn_id") == turn_id and item.get("audio_file")),
                        None
                    )
                    if not record or not (AUDIO_DIR / record["audio_file"]).is_file():
                        return self.send_json(404, {"error": "preview_turn_not_found"})
                result = DEV_UI.enqueue(action, turn_id)
                return self.send_json(202, result)
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError) as exc:
                return self.send_json(400, {"error": str(exc) or "invalid_json"})
            except PermissionError as exc:
                return self.send_json(403, {"error": str(exc)})
            except RuntimeError as exc:
                return self.send_json(409, {"error": str(exc)})

        if path == "/api/dev/ui/heartbeat":
            if not DEV_ADAPTER_ENABLED:
                return self.send_json(404, {"error": "development_adapter_disabled"})
            try:
                data = self.read_request_json(4096)
                result = DEV_UI.heartbeat(
                    data.get("client_id"), data.get("playback"), data.get("caption")
                )
                return self.send_json(200, result)
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError) as exc:
                return self.send_json(400, {"error": str(exc) or "invalid_json"})
            except PermissionError as exc:
                return self.send_json(403, {"error": str(exc)})

        if path == "/api/dev/ui/ack":
            if not DEV_ADAPTER_ENABLED:
                return self.send_json(404, {"error": "development_adapter_disabled"})
            try:
                data = self.read_request_json(2048)
                result = DEV_UI.acknowledge(
                    data.get("client_id"), data.get("command_id"),
                    data.get("status"), data.get("error")
                )
                return self.send_json(200, result)
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError) as exc:
                return self.send_json(400, {"error": str(exc) or "invalid_json"})
            except PermissionError as exc:
                return self.send_json(403, {"error": str(exc)})

        if path == "/api/preview/turn":
            try:
                data = self.read_request_json(8192)
                if not isinstance(data, dict):
                    return self.send_json(400, {"error": "invalid_json"})
                role = data.get("role")
                prompt = data.get("prompt")
                if role not in PREVIEW_HOSTS:
                    return self.send_json(400, {"error": "unknown_host"})
                if not isinstance(prompt, str) or not prompt.strip():
                    return self.send_json(400, {"error": "prompt_required"})
                prompt = prompt.strip()
                if len(prompt) > 2000:
                    return self.send_json(400, {"error": "prompt_too_long"})
                tts = tts_state()
                if tts.get("status") != "ready":
                    return self.send_json(503, {
                        "error": "tts_unavailable",
                        "message": "The local TTS service is not ready yet."
                    })
                if not LIVE_TURN_LOCK.acquire(blocking=False):
                    return self.send_json(409, {
                        "error": "preview_busy",
                        "message": "Another spoken preview turn is already running."
                    })
                try:
                    reply, inference_metrics = generate_live_preview_reply(prompt)
                    text_completed_at = time.monotonic()
                    audio, tts_metrics = synthesize_preview_audio(
                        role, reply, text_completed_at=text_completed_at
                    )
                    turn_id = uuid.uuid4().hex
                    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
                    audio_path = AUDIO_DIR / (turn_id + ".wav")
                    temporary = audio_path.with_suffix(".wav.tmp")
                    temporary.write_bytes(audio)
                    os.replace(temporary, audio_path)
                    host = PREVIEW_HOSTS[role]
                    record = {
                        "schema_version": 1,
                        "turn_id": turn_id,
                        "speaker_id": role,
                        "speaker_name": host["name"],
                        "content": reply,
                        "created_at": now(),
                        "audio_url": "/api/preview/audio/" + turn_id + ".wav",
                        "audio_file": audio_path.name,
                        "voice": tts_metrics.get("voice", host["voice"]),
                        "tts": tts_metrics,
                        "inference": inference_metrics,
                        "preview": True
                    }
                    save_preview_turn(record)
                    return self.send_json(200, {
                        "ok": True,
                        "turn": {key: value for key, value in record.items() if key != "audio_file"}
                    })
                finally:
                    LIVE_TURN_LOCK.release()
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError):
                return self.send_json(400, {"error": "invalid_json"})
            except RuntimeError as exc:
                code = str(exc)
                status = 409 if code in ("model_operation_busy", "inference_model_state_unexpected") else 502
                return self.send_json(status, {
                    "error": code, "message": code.replace("_", " ")
                })
            except (TimeoutError, OSError) as exc:
                return self.send_json(504, {
                    "error": "preview_timeout_or_io_error",
                    "message": type(exc).__name__
                })
            except Exception as exc:
                return self.send_json(502, {
                    "error": "preview_turn_failed",
                    "message": type(exc).__name__
                })

        if path == "/api/lab/test":
            try:
                data = self.read_request_json(12000)
                if not isinstance(data, dict):
                    return self.send_json(400, {"error": "invalid_json"})
                model = data.get("model")
                prompt = data.get("prompt")
                excerpt = data.get("reference_excerpt", "")
                if model not in MODEL_LAB_MODELS:
                    return self.send_json(400, {"error": "model_not_allowed"})
                if not isinstance(prompt, str) or not prompt.strip():
                    return self.send_json(400, {"error": "prompt_required"})
                if not isinstance(excerpt, str):
                    return self.send_json(400, {"error": "reference_excerpt_must_be_text"})
                prompt = prompt.strip()
                excerpt = excerpt.strip()
                if len(prompt) > 2000 or len(excerpt) > 3500:
                    return self.send_json(400, {"error": "test_input_too_long"})
                if not MODEL_OPERATION_LOCK.acquire(blocking=False):
                    return self.send_json(409, {
                        "error": "model_test_busy",
                        "message": "Another model test is already running. Run models sequentially on this 8 GB GPU."
                    })
                try:
                    available = ollama_request("/api/tags").get("models", [])
                    available_names = {item.get("name") for item in available if item.get("name")}
                    if model not in available_names:
                        return self.send_json(409, {
                            "error": "model_not_downloaded",
                            "message": "The selected test model is not installed in the project Ollama store."
                        })
                    record = run_model_lab_exclusive_test(model, prompt, excerpt)
                    save_model_lab_record(record)
                    return self.send_json(200, {"ok": True, "result": record})
                finally:
                    MODEL_OPERATION_LOCK.release()
            except OverflowError:
                return self.send_json(413, {"error": "payload_too_large"})
            except (ValueError, UnicodeDecodeError, AttributeError):
                return self.send_json(400, {"error": "invalid_json"})
            except (TimeoutError, OSError) as exc:
                return self.send_json(504, {
                    "error": "model_test_timeout_or_io_error",
                    "message": type(exc).__name__
                })
            except Exception as exc:
                return self.send_json(502, {
                    "error": "model_test_failed",
                    "message": type(exc).__name__
                })

        if path == "/api/trio/start":
            tts = tts_state()
            if tts.get("status") != "ready":
                return self.send_json(503, {
                    "error": "tts_unavailable",
                    "message": "Pocket TTS must be ready before starting the spoken Trio runtime."
                })
            inference = inference_state()
            if inference.get("provider") != "ollama" or inference.get("status") == "unavailable":
                return self.send_json(503, {
                    "error": "inference_unavailable",
                    "message": "The configured local inference provider is unavailable."
                })
            if INFERENCE_MODEL not in inference.get("available_models", []):
                return self.send_json(409, {
                    "error": "inference_model_not_installed",
                    "message": "The configured Gemma inference model is not installed."
                })
            try:
                result = start_trio_runtime()
                return self.send_json(200, {"ok": True, **result})
            except RuntimeError as exc:
                return self.send_json(409, {
                    "error": str(exc), "message": str(exc).replace("_", " ")
                })

        if path == "/api/trio/stop":
            return self.send_json(200, stop_trio_runtime())

        if path in ("/api/models/load", "/api/models/unload"):
            return self.send_json(409, {
                "error": "runtime_not_ready",
                "message": "Inference model lifecycle routes are not available."
            })
        return self.send_json(404, {"error": "not_found"})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    if not TOPIC_FILE.exists():
        write_json(TOPIC_FILE, {"schema_version": 1, "title": "", "context": "", "updated_at": None})
    if not RUNTIME_FILE.exists():
        write_json(RUNTIME_FILE, {
            "schema_version": 1,
            "trio_running": False,
            "director_running": False,
            "stop_latched": True,
            "updated_at": None
        })
    if not INPUTS_FILE.exists():
        write_json(INPUTS_FILE, {"schema_version": 1, "events": []})
    if not MODEL_LAB_FILE.exists():
        write_json(MODEL_LAB_FILE, {"schema_version": 1, "records": []})
    if not CONVERSATION_FILE.exists():
        write_json(CONVERSATION_FILE, {
            "schema_version": 1, "messages": [], "next_host_index": 0,
            "updated_at": None
        })
    # A process restart is always a safe stop. Recover any event that was marked
    # processing when the previous harness exited, so it can be retried once.
    TRIO_STOP_EVENT.set()
    recover_processing_events()
    startup_state = runtime()
    if startup_state.get("trio_running") or startup_state.get("director_running"):
        startup_state.update({
            "trio_running": False,
            "director_running": False,
            "stop_latched": True,
            "updated_at": now()
        })
        save_runtime_state(startup_state)
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()