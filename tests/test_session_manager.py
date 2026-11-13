import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from ved_ai.application.session_manager import SessionManager, TaskRunner
from ved_ai.infrastructure.ollama_runtime import OllamaRuntime


def response(content):
    return SimpleNamespace(message=SimpleNamespace(content=content))


class TaskRunnerTests(unittest.TestCase):
    def setUp(self):
        self.runner = TaskRunner("test instruction", OllamaRuntime())
        self.statuses = []
        self.replies = []
        self.failures = []
        self.runner.status_changed.connect(self.statuses.append)
        self.runner.reply_ready.connect(self.replies.append)
        self.runner.failed.connect(self.failures.append)
        self.client_patch = patch("ved_ai.infrastructure.ollama_runtime.Client")
        self.client = self.client_patch.start()
        self.addCleanup(self.client_patch.stop)
        self.chat = self.client.return_value.chat

    def test_valid_answer_and_bounded_request(self):
        self.chat.return_value = response('{"answer": "  hello  "}')

        self.runner.run()

        self.assertEqual(self.statuses, ["Running", "Completed"])
        self.assertEqual(self.replies, ["hello"])
        self.assertEqual(self.failures, [])
        self.client.assert_called_once_with(timeout=30.0)
        self.assertEqual(self.chat.call_args.kwargs["model"], "qwen3:4b")

    def test_invalid_answer_types_are_rejected(self):
        for content in (
            '{"answer": null}',
            '{"answer": 42}',
            '{"answer": true}',
            '{"answer": {"internal": "data"}}',
            '{"answer": []}',
            "{}",
            "[]",
            "null",
            "invalid json",
        ):
            with self.subTest(content=content):
                self.statuses.clear()
                self.failures.clear()
                self.chat.return_value = response(content)

                self.runner.run()

                self.assertEqual(self.statuses, ["Running", "Failed"])
                self.assertEqual(self.replies, [])
                self.assertEqual(len(self.failures), 1)
                self.assertIn("required JSON answer", self.failures[0])

    def test_blank_answers_fail(self):
        for content in ("", '{"answer": "   "}'):
            with self.subTest(content=content):
                self.chat.return_value = response(content)
                self.runner.run()
                self.assertEqual(self.statuses[-1], "Failed")
                self.assertEqual(self.replies, [])

    def test_provider_error_fails_without_retry_or_switch(self):
        self.chat.side_effect = RuntimeError("model unavailable")

        self.runner.run()

        self.assertEqual(self.statuses, ["Running", "Failed"])
        self.assertEqual(self.replies, [])
        self.assertEqual(self.failures, ["RuntimeError: model unavailable"])
        self.client.assert_called_once()
        self.chat.assert_called_once()

    def test_stop_before_request_skips_provider(self):
        self.runner.stop()

        self.runner.run()

        self.assertEqual(self.statuses[-1], "Stopped")
        self.client.assert_not_called()

    def test_stop_during_request_suppresses_model_answer(self):
        def stopped_response(**kwargs):
            self.runner.stop()
            return response('{"answer": "late answer"}')

        self.chat.side_effect = stopped_response

        self.runner.run()

        self.assertEqual(self.statuses[-1], "Stopped")
        self.assertEqual(self.replies, ["Task stopped."])
        self.assertEqual(self.failures, [])

    def test_stopped_request_error_remains_stopped(self):
        def stopped_error(**kwargs):
            self.runner.stop()
            raise TimeoutError("request timed out")

        self.chat.side_effect = stopped_error

        self.runner.run()

        self.assertEqual(self.statuses[-1], "Stopped")
        self.assertEqual(self.failures, [])


class ShutdownTests(unittest.TestCase):
    def test_shutdown_reports_worker_still_running(self):
        sessions = SessionManager(OllamaRuntime())
        sessions._runner = Mock()
        sessions._runner.isRunning.return_value = True
        sessions._runner.wait.return_value = False

        self.assertFalse(sessions.shutdown())
        sessions._runner.stop.assert_called_once()
        sessions._runner.wait.assert_called_once_with(10000)

    def test_shutdown_without_worker_is_complete(self):
        self.assertTrue(SessionManager(OllamaRuntime()).shutdown())


if __name__ == "__main__":
    unittest.main()
