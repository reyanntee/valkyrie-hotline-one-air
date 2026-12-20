import unittest
from unittest.mock import patch

import app


class FakeOllama:
    def __init__(self, loaded=None):
        self.loaded = list(loaded or [])
        self.calls = []

    def request(self, path, payload=None, timeout=2):
        self.calls.append((path, payload))
        if path == "/api/version":
            return {"version": "test"}
        if path == "/api/tags":
            return {"models": [{"name": name} for name in app.MODEL_LAB_MODELS]}
        if path == "/api/ps":
            return {"models": [{"name": name} for name in self.loaded]}
        if path == "/api/generate":
            model = payload["model"]
            if payload.get("keep_alive") == 0:
                self.loaded = [name for name in self.loaded if name != model]
            elif model not in self.loaded:
                self.loaded.append(model)
            return {"done": True}
        raise AssertionError("Unexpected Ollama path: " + path)


class ModelLifecycleTests(unittest.TestCase):
    def test_switch_unloads_other_model_before_loading_selected_model(self):
        fake = FakeOllama(["nemotron-3.5-bolt:e4b"])
        with patch.object(app, "INFERENCE_URL", "http://fake"), patch.object(
            app, "ollama_request", side_effect=fake.request
        ):
            state = app.load_inference_model("gemma4:e4b")

        generate_calls = [
            payload for path, payload in fake.calls if path == "/api/generate"
        ]
        self.assertEqual(generate_calls[0]["keep_alive"], 0)
        self.assertEqual(generate_calls[0]["model"], "nemotron-3.5-bolt:e4b")
        self.assertEqual(generate_calls[1]["model"], "gemma4:e4b")
        self.assertEqual(generate_calls[1]["keep_alive"], "5m")
        self.assertEqual(state["loaded_models"], ["gemma4:e4b"])

    def test_unload_releases_every_loaded_model(self):
        fake = FakeOllama(["gemma4:e4b", "nemotron-3.5-bolt:e4b"])
        with patch.object(app, "INFERENCE_URL", "http://fake"), patch.object(
            app, "ollama_request", side_effect=fake.request
        ):
            state = app.unload_inference_models()

        unload_calls = [
            payload for path, payload in fake.calls
            if path == "/api/generate" and payload.get("keep_alive") == 0
        ]
        self.assertEqual(len(unload_calls), 2)
        self.assertEqual(state["loaded_models"], [])

    def test_model_lab_unloads_existing_and_test_model(self):
        fake = FakeOllama(["gemma4:e4b"])

        def fake_lab_run(model, prompt, excerpt):
            self.assertEqual(fake.loaded, [])
            fake.loaded.append(model)
            return {"model": model, "response": "test response"}

        with patch.object(app, "INFERENCE_URL", "http://fake"), patch.object(
            app, "ollama_request", side_effect=fake.request
        ), patch.object(app, "run_model_lab_test", side_effect=fake_lab_run):
            result = app.run_model_lab_exclusive_test(
                "nemotron-3.5-bolt:e4b", "prompt", ""
            )

        unload_calls = [
            payload for path, payload in fake.calls
            if path == "/api/generate" and payload.get("keep_alive") == 0
        ]
        self.assertEqual(result["model"], "nemotron-3.5-bolt:e4b")
        self.assertEqual(
            [call["model"] for call in unload_calls],
            ["gemma4:e4b", "nemotron-3.5-bolt:e4b"]
        )
        self.assertEqual(fake.loaded, [])

    def test_unapproved_model_name_is_rejected_before_api_access(self):
        fake = FakeOllama()
        with patch.object(app, "ollama_request", side_effect=fake.request):
            with self.assertRaises(ValueError):
                app.load_inference_model("unapproved:model")
        self.assertEqual(fake.calls, [])


if __name__ == "__main__":
    unittest.main()