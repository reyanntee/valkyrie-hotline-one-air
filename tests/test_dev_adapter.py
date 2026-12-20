import unittest

from dev_adapter import DevelopmentUIAdapter


TURN = "a" * 32


class DevelopmentUIAdapterTests(unittest.TestCase):
    def setUp(self):
        self.adapter = DevelopmentUIAdapter(enabled=True)
        self.client_id = self.adapter.connect()["client_id"]

    def test_disabled_adapter_refuses_access(self):
        adapter = DevelopmentUIAdapter(enabled=False)
        with self.assertRaises(PermissionError):
            adapter.snapshot()

    def test_connect_returns_one_scoped_client(self):
        self.assertTrue(self.adapter.snapshot()["client_connected"])
        with self.assertRaises(PermissionError):
            self.adapter.poll("b" * 32)

    def test_backend_queues_play_and_webui_consumes_it(self):
        queued = self.adapter.enqueue("play", TURN)
        command = self.adapter.poll(self.client_id)["command"]
        self.assertEqual(command, queued["command"])
        self.assertEqual(command["action"], "play")

    def test_pause_and_stop_do_not_need_turn_id(self):
        for action in ("pause", "stop", "caption_hide"):
            self.adapter.enqueue(action, None)
            command = self.adapter.poll(self.client_id)["command"]
            self.assertEqual(command["action"], action)

    def test_invalid_action_is_rejected(self):
        with self.assertRaises(ValueError):
            self.adapter.enqueue("execute_script", TURN)

    def test_play_requires_valid_turn_id(self):
        with self.assertRaises(ValueError):
            self.adapter.enqueue("play", "../../etc/passwd")

    def test_heartbeat_reports_playback_and_caption(self):
        self.adapter.heartbeat(
            self.client_id,
            {"state": "playing", "turn_id": TURN, "position_ms": 650, "duration_ms": 3000},
            {"visible": True, "turn_id": TURN, "speaker": "Freya", "text": "Spoken caption"}
        )
        state = self.adapter.snapshot()
        self.assertEqual(state["playback"]["state"], "playing")
        self.assertEqual(state["playback"]["position_ms"], 650)
        self.assertTrue(state["caption"]["visible"])
        self.assertEqual(state["caption"]["text"], "Spoken caption")

    def test_command_ack_is_recorded(self):
        command = self.adapter.enqueue("play", TURN)["command"]
        self.adapter.poll(self.client_id)
        ack = self.adapter.acknowledge(
            self.client_id, command["command_id"], "started"
        )
        self.assertEqual(ack["ack"]["status"], "started")
        self.assertEqual(self.adapter.snapshot()["last_ack"]["command_id"], command["command_id"])

    def test_queue_is_bounded(self):
        for _ in range(32):
            self.adapter.enqueue("caption_hide", None)
        with self.assertRaises(RuntimeError):
            self.adapter.enqueue("caption_hide", None)


if __name__ == "__main__":
    unittest.main()