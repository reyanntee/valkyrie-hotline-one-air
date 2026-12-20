import json
from io import BytesIO
from pathlib import Path
import tempfile
import threading
import unittest
import wave
from unittest.mock import patch

import app


def wav_bytes():
    output = BytesIO()
    with wave.open(output, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(24000)
        handle.writeframes(b"\0\0" * 2400)
    return output.getvalue()


def ollama_reply(content):
    return {
        "message": {"content": content},
        "prompt_eval_count": 180,
        "eval_count": 32,
        "eval_duration": 500_000_000,
        "total_duration": 900_000_000
    }


class ConversationRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.patches = [
            patch.object(app, "DATA", root),
            patch.object(app, "CONVERSATION_FILE", root / "conversation.json"),
            patch.object(app, "INPUTS_FILE", root / "incoming_events.json"),
            patch.object(app, "RUNTIME_FILE", root / "runtime.json"),
            patch.object(app, "AUDIO_DIR", root / "audio"),
            patch.object(app, "CONVERSATION_LOCK", threading.RLock()),
            patch.object(app, "INPUTS_LOCK", threading.Lock()),
            patch.object(app, "MODEL_OPERATION_LOCK", threading.Lock()),
            patch.object(app, "RUNTIME_LOCK", threading.Lock()),
            patch.object(app, "INFERENCE_MODEL", "gemma4:e4b"),
        ]
        for item in self.patches:
            item.start()
        app.TRIO_STOP_EVENT.clear()
        app.write_json(app.CONVERSATION_FILE, {
            "schema_version": 1, "messages": [], "next_host_index": 0,
            "updated_at": None
        })
        app.write_json(app.INPUTS_FILE, {"schema_version": 1, "events": []})

    def tearDown(self):
        app.TRIO_STOP_EVENT.set()
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def add_listener_message(self, message, event_id="event-1"):
        app.save_conversation_message({
            "schema_version": 1, "turn_id": event_id, "event_id": event_id,
            "speaker_id": "user", "speaker_name": "You",
            "content": message, "created_at": app.now(), "status": "pending",
            "trio_turn": False, "preview": False
        })
        return {
            "event_id": event_id, "speaker_id": "user",
            "speaker_name": "You", "content": message
        }

    def test_three_hosts_share_actual_prior_dialogue_and_save_audio(self):
        cue = (
            "Imagine a fictional evening market on a former ferry pier. There are twelve "
            "independent vendors, a small stage and one nearby residential block. No budget "
            "or event hours are decided. What would make it welcoming without disturbing neighbours?"
        )
        event = self.add_listener_message(cue)
        replies = [
            "The stage could give the market a little identity, but the strongest feature may be the vendors themselves.",
            "I would keep the first trial modest: short sets, a clear finish time and a route that does not funnel everyone past the homes.",
            "And leave a quiet edge where people can sit and talk. Not everyone comes for the music, and that is perfectly fine."
        ]
        requests = []

        def fake_ollama(path, payload=None, timeout=2):
            self.assertEqual(path, "/api/chat")
            requests.append(payload)
            return ollama_reply(replies[len(requests) - 1])

        with patch.object(app, "inference_state", return_value={
            "provider": "ollama", "status": "model_loaded",
            "loaded_models": ["gemma4:e4b"], "available_models": ["gemma4:e4b"]
        }), patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "topic", return_value={
                 "title": "A market after dark",
                 "context": "Fictional audition scenario. No budget, hours or schedule are approved."
             }), patch.object(app, "select_director_host_order", return_value=(
                 ["freya", "silmeria", "lenneth"], "test_order"
             )), patch.object(app, "ollama_request", side_effect=fake_ollama), \
             patch.object(app, "synthesize_preview_audio", return_value=(
                 wav_bytes(), {
                     "engine": "pocket-tts-4.0.1", "voice": "anna",
                     "sample_rate": 24000, "first_audio_ms": 140,
                     "generation_ms": 800, "duration_ms": 1200,
                     "real_time_factor": 1.5
                 }
             )):
            result = app.run_director_exchange(event)

        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["generated_turns"], 3)
        records = app.conversation_records()
        host_records = [record for record in records if record.get("trio_turn")]
        self.assertEqual(
            [record["speaker_id"] for record in host_records],
            ["freya", "silmeria", "lenneth"]
        )
        self.assertEqual(len(requests), 3)
        self.assertTrue(any(
            item.get("role") == "assistant" and item.get("content") == replies[0]
            for item in requests[1]["messages"]
        ))
        self.assertTrue(any(
            item.get("role") == "assistant" and item.get("content") == replies[1]
            for item in requests[2]["messages"]
        ))
        for record in host_records:
            audio_path = app.AUDIO_DIR / record["audio_file"]
            self.assertTrue(audio_path.is_file())
            self.assertTrue(audio_path.read_bytes().startswith(b"RIFF"))
            self.assertEqual(record["preview"], False)

    def test_host_can_pass_without_blocking_later_distinct_contribution(self):
        event = self.add_listener_message("Let's talk about the market.", "event-pass")
        replies = ["[[PASS]]", "The layout should leave a clear path along the waterfront.", "A quieter seating area would give families another reason to stay."]
        calls = []

        def fake_ollama(path, payload=None, timeout=2):
            calls.append(payload)
            return ollama_reply(replies[len(calls) - 1])

        with patch.object(app, "inference_state", return_value={
            "provider": "ollama", "status": "model_loaded",
            "loaded_models": ["gemma4:e4b"], "available_models": ["gemma4:e4b"]
        }), patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "topic", return_value={"title": "Market", "context": "Fictional."}), \
             patch.object(app, "select_director_host_order", return_value=(
                 ["freya", "silmeria", "lenneth"], "test_order"
             )), patch.object(app, "ollama_request", side_effect=fake_ollama), \
             patch.object(app, "synthesize_preview_audio", return_value=(
                 wav_bytes(), {"engine": "pocket-tts", "voice": "eve",
                               "sample_rate": 24000, "first_audio_ms": 100,
                               "generation_ms": 800, "duration_ms": 1200,
                               "real_time_factor": 1.5}
             )):
            result = app.run_director_exchange(event)

        host_records = [record for record in app.conversation_records() if record.get("trio_turn")]
        self.assertEqual(result["generated_turns"], 2)
        self.assertEqual([record["speaker_id"] for record in host_records], ["silmeria", "lenneth"])
        self.assertEqual(len(calls), 3)
        self.assertNotIn("[[PASS]]", json.dumps(app.public_conversation_records()))

    def test_director_selection_uses_mention_relevance_then_rotation(self):
        self.assertEqual(app.select_director_host_order("Freya, give us the cultural angle")[1], "direct_mention")
        self.assertEqual(app.select_director_host_order("How will the budget and maintenance work?")[1], "cue_relevance")
        first, reason = app.select_director_host_order("What do you each think?")
        self.assertEqual(reason, "balanced_rotation")
        second, reason = app.select_director_host_order("Another open question")
        self.assertEqual(reason, "balanced_rotation")
        self.assertNotEqual(first[0], second[0])

    def test_director_honours_first_host_mentioned_in_text_order(self):
        ordered, reason = app.select_director_host_order(
            "Lenneth, take this first, then Freya can add a thought."
        )
        self.assertEqual(reason, "direct_mention")
        self.assertEqual(ordered[0], "lenneth")

    def test_trio_speech_sanitizer_removes_markdown_without_rewording(self):
        raw = "Freya: I like the *local* stage, not the **big** show."
        clean = app.sanitize_trio_speech(raw)
        self.assertEqual(
            clean,
            "I like the local stage, not the big show."
        )

    def test_trio_prompt_has_soft_spoken_pacing_not_a_hard_word_cap(self):
        prompt = app.build_trio_system_prompt(
            "freya", {"title": "Test", "context": "Fictional notes."}
        )
        self.assertIn("Speak only in natural, contemporary English.", prompt)
        self.assertIn("Around 25–40 words", prompt)
        self.assertIn("never a limit", prompt)
        self.assertIn("Lead with the actual reaction or point; skip the warm-up.", prompt)
        self.assertIn("Build on one specific detail", prompt)
        self.assertIn("do not repeatedly start with 'If...'", prompt)
        self.assertIn("not a columnist or consultant", prompt)
        self.assertEqual(
            [app.PREVIEW_HOSTS[role]["voice"] for role in ("freya", "silmeria", "lenneth")],
            ["jane", "eve", "mary"]
        )

    def test_next_host_text_generates_while_current_tts_is_running(self):
        event = self.add_listener_message("Let's discuss the market.", "event-lookahead")
        tts_started = threading.Event()
        next_model_started = threading.Event()
        requests = []

        def fake_ollama(path, payload=None, timeout=2):
            requests.append(payload)
            if len(requests) == 2:
                self.assertTrue(tts_started.wait(2), "current TTS did not start before look-ahead inference")
                next_model_started.set()
            return ollama_reply("A distinct point about the market.")

        def fake_tts(role, text, text_completed_at=None):
            if role == "freya":
                tts_started.set()
                self.assertTrue(next_model_started.wait(2), "next model turn did not overlap current TTS")
            return wav_bytes(), {
                "engine": "pocket-tts", "voice": role, "sample_rate": 24000,
                "first_audio_ms": 100, "generation_ms": 800,
                "duration_ms": 1200, "real_time_factor": 1.5,
                "text_to_tts_ms": 0
            }

        with patch.object(app, "inference_state", return_value={
            "provider": "ollama", "status": "model_loaded",
            "loaded_models": ["gemma4:e4b"], "available_models": ["gemma4:e4b"]
        }), patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "topic", return_value={"title": "Market", "context": "Fictional."}), \
             patch.object(app, "select_director_host_order", return_value=(
                 ["freya", "silmeria", "lenneth"], "test_order"
             )), patch.object(app, "ollama_request", side_effect=fake_ollama), \
             patch.object(app, "synthesize_preview_audio", side_effect=fake_tts), \
             patch.object(app, "pending_inputs", return_value=[]):
            result = app.run_director_exchange(event)

        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["generated_turns"], 3)
        self.assertEqual(len(requests), 3)

    def test_pending_event_transitions_and_transcript_status_stays_in_sync(self):
        event = {
            "schema_version": 1, "event_id": "event-status",
            "event_type": "user_input", "speaker_id": "user",
            "speaker_name": "You", "content": "A test cue",
            "created_at": app.now(), "status": "pending"
        }
        app.write_json(app.INPUTS_FILE, {"schema_version": 1, "events": [event]})
        app.save_conversation_message({
            "schema_version": 1, "turn_id": event["event_id"],
            "event_id": event["event_id"], "speaker_id": "user",
            "speaker_name": "You", "content": event["content"],
            "created_at": event["created_at"], "status": "pending"
        })

        claimed = app.take_next_pending_event()
        self.assertEqual(claimed["status"], "processing")
        self.assertEqual(app.conversation_records()[0]["status"], "processing")
        app.update_director_event_status(event["event_id"], "consumed")
        input_state = app.read_json(app.INPUTS_FILE, {})
        self.assertEqual(input_state["events"][0]["status"], "consumed")
        self.assertEqual(app.conversation_records()[0]["status"], "consumed")

    def test_history_messages_preserve_host_identity_but_not_role_prefix(self):
        messages = app.build_shared_history_messages([
            {"speaker_id": "user", "content": "What about music?"},
            {"speaker_id": "freya", "speaker_name": "Freya", "content": "The stage gives it a focal point."},
            {"speaker_id": "silmeria", "speaker_name": "Silmeria", "content": "Only if the set ends on time."}
        ])
        self.assertEqual(messages[0]["role"], "user")
        self.assertIn("Listener cue", messages[0]["content"])
        self.assertIn("Freya", messages[1]["content"])
        self.assertEqual(messages[2]["content"], "The stage gives it a focal point.")
        self.assertIn("Silmeria", messages[3]["content"])
        self.assertEqual(messages[4]["content"], "Only if the set ends on time.")

    def test_audience_event_instructions_cover_donations_superchats_and_raids(self):
        donation = app.build_audience_event_instruction({
            "event_type": "donation", "display_name": "ViewerA", "amount": "$5"
        })
        self.assertIn("DONATION", donation)
        self.assertIn("ViewerA", donation)
        self.assertIn("$5", donation)
        self.assertIn("Thank the supporter", donation)

        superchat = app.build_audience_event_instruction({
            "event_type": "superchat", "display_name": "ViewerB", "amount": "$10"
        })
        self.assertIn("SUPERCHAT", superchat)
        self.assertIn("ViewerB", superchat)

        raid = app.build_audience_event_instruction({
            "event_type": "raid", "display_name": "RaidParty", "viewer_count": 42
        })
        self.assertIn("RAID", raid)
        self.assertIn("RaidParty", raid)
        self.assertIn("42 viewers", raid)

    def test_shared_history_preserves_audience_event_type_and_name(self):
        messages = app.build_shared_history_messages([
            {
                "speaker_id": "user", "speaker_name": "ViewerA",
                "event_type": "superchat", "content": "What do you think?"
            }
        ])
        self.assertEqual(messages[0]["role"], "user")
        self.assertIn("Audience superchat", messages[0]["content"])
        self.assertIn("What do you think?", messages[0]["content"])

    def test_director_yields_after_current_turn_when_audience_event_arrives(self):
        event = self.add_listener_message("Let's discuss the market.", "event-yield")
        queued = {"event_id": "event-donation", "event_type": "donation", "status": "pending"}
        calls = []

        def fake_ollama(path, payload=None, timeout=2):
            calls.append(payload)
            return ollama_reply("The market should have a quiet seating area.")

        with patch.object(app, "inference_state", return_value={
            "provider": "ollama", "status": "model_loaded",
            "loaded_models": ["gemma4:e4b"], "available_models": ["gemma4:e4b"]
        }), patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "topic", return_value={"title": "Market", "context": "Fictional."}), \
             patch.object(app, "select_director_host_order", return_value=(
                 ["freya", "silmeria", "lenneth"], "test_order"
             )), patch.object(app, "ollama_request", side_effect=fake_ollama), \
             patch.object(app, "synthesize_preview_audio", return_value=(
                 wav_bytes(), {"engine": "pocket-tts", "voice": "anna",
                               "sample_rate": 24000, "first_audio_ms": 100,
                               "generation_ms": 800, "duration_ms": 1200,
                               "real_time_factor": 1.5}
             )), patch.object(app, "pending_inputs", side_effect=[[queued]]):
            result = app.run_director_exchange(event)

        self.assertEqual(result["status"], "yield_to_audience")
        self.assertEqual(result["generated_turns"], 1)
        self.assertEqual(len(calls), 1)
        host_records = [record for record in app.conversation_records() if record.get("trio_turn")]
        self.assertEqual(len(host_records), 1)

    def test_show_continuation_prompt_keeps_live_topic_moving(self):
        event = {
            "event_id": None, "event_type": "show_continuation",
            "speaker_id": "director", "speaker_name": "Director",
            "content": "Continue the saved topic."
        }
        calls = []
        replies = [
            "The pier could use one clear focal point.",
            "But the route through the stalls matters just as much.",
            "And somewhere quieter would help people stay together."
        ]

        def fake_ollama(path, payload=None, timeout=2):
            calls.append(payload)
            return ollama_reply(replies[len(calls) - 1])

        with patch.object(app, "inference_state", return_value={
            "provider": "ollama", "status": "model_loaded",
            "loaded_models": ["gemma4:e4b"], "available_models": ["gemma4:e4b"]
        }), patch.object(app, "tts_state", return_value={"status": "ready"}), \
             patch.object(app, "topic", return_value={"title": "Market", "context": "Fictional."}), \
             patch.object(app, "select_director_host_order", return_value=(
                 ["freya", "silmeria", "lenneth"], "balanced_rotation"
             )), patch.object(app, "ollama_request", side_effect=fake_ollama), \
             patch.object(app, "synthesize_preview_audio", return_value=(
                 wav_bytes(), {"engine": "pocket-tts", "voice": "anna",
                               "sample_rate": 24000, "first_audio_ms": 100,
                               "generation_ms": 800, "duration_ms": 1200,
                               "real_time_factor": 1.5}
             )), patch.object(app, "pending_inputs", return_value=[]):
            result = app.run_director_exchange(event)

        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["generated_turns"], 3)
        self.assertIn(
            "Continue the live podcast",
            calls[0]["messages"][-1]["content"]
        )

    def test_start_and_stop_manage_background_director_lifecycle(self):
        app.write_json(app.INPUTS_FILE, {"schema_version": 1, "events": []})
        with patch.object(app, "DEV_ADAPTER_ENABLED", False):
            started = app.start_trio_runtime()
            worker = app.TRIO_THREAD
            self.assertTrue(started["started"])
            self.assertTrue(app.runtime()["trio_running"])
            stopped = app.stop_trio_runtime()
            self.assertTrue(stopped["runtime"]["stop_latched"])
            worker.join(timeout=2)
        self.assertFalse(worker.is_alive())
        self.assertFalse(app.runtime()["trio_running"])
        self.assertTrue(app.runtime()["stop_latched"])
        self.assertIsNone(app.TRIO_THREAD)

    def test_startup_recovery_requeues_interrupted_processing_event(self):
        app.write_json(app.INPUTS_FILE, {
            "schema_version": 1,
            "events": [{
                "event_id": "recover-me", "status": "processing",
                "processing_started_at": app.now(), "content": "unfinished cue"
            }]
        })
        app.recover_processing_events()
        state = app.read_json(app.INPUTS_FILE, {})
        self.assertEqual(state["events"][0]["status"], "pending")
        self.assertNotIn("processing_started_at", state["events"][0])


if __name__ == "__main__":
    unittest.main()