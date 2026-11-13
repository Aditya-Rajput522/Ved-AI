import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QApplication

from ved_ai.application.session_manager import SessionManager
from ved_ai.infrastructure.ollama_runtime import OllamaRuntime
from ved_ai.ui.main_window import MainWindow


class MainWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.sessions = SessionManager(OllamaRuntime())
        self.window = MainWindow(self.sessions)
        self.addCleanup(self.window.close)

    def test_browser_approval_keeps_send_disabled_during_inference(self):
        self.window._status_changed("Running")

        self.sessions.approve_demo_request()

        self.assertFalse(self.window.send.isEnabled())
        self.assertEqual(self.window.status.text(), "Status: Running")
        self.assertEqual(self.window.approve.text(), "Approve next browser task")

    def test_unsupported_pause_and_resume_preserve_running_status(self):
        self.window._status_changed("Running")

        self.sessions.pause_task()
        self.sessions.resume_task()

        self.assertEqual(self.window.status.text(), "Status: Running")
        self.assertFalse(self.window.send.isEnabled())
        self.assertFalse(self.window.pause.isEnabled())
        self.assertFalse(self.window.resume.isEnabled())

    def test_enter_during_inference_preserves_pending_input(self):
        self.window._status_changed("Running")
        self.window.input.setText("next instruction")
        with patch.object(self.sessions, "submit_instruction") as submit:
            self.window._send()

        submit.assert_not_called()
        self.assertEqual(self.window.input.text(), "next instruction")
        self.assertEqual(self.window.transcript.toPlainText(), "")

    def test_rejected_submission_preserves_input_and_transcript(self):
        self.window.input.setText("pending instruction")
        with patch.object(self.sessions, "submit_instruction", return_value=False):
            self.window._send()

        self.assertEqual(self.window.input.text(), "pending instruction")
        self.assertEqual(self.window.transcript.toPlainText(), "")

    def test_provider_error_restores_controls(self):
        with patch("ved_ai.infrastructure.ollama_runtime.Client") as client:
            client.return_value.chat.side_effect = RuntimeError("model unavailable")
            with patch("ved_ai.ui.main_window.QMessageBox.warning") as warning:
                self.window.input.setText("test instruction")
                self.window._send()
                self.assertTrue(self.sessions._runner.wait(1000))
                self.app.processEvents()

                warning.assert_called_once()
                self.assertEqual(self.window.status.text(), "Status: Failed")
                self.assertTrue(self.window.send.isEnabled())
                self.assertFalse(self.window.stop.isEnabled())

    def test_background_worker_updates_existing_ui(self):
        with patch("ved_ai.infrastructure.ollama_runtime.Client") as client:
            client.return_value.chat.return_value = SimpleNamespace(
                message=SimpleNamespace(content='{"answer": "hello <world>"}')
            )
            self.window.input.setText("<test instruction>")
            self.window._send()
            self.assertTrue(self.sessions._runner.wait(1000))
            self.app.processEvents()

        transcript = self.window.transcript.toPlainText()
        self.assertIn("You: <test instruction>", transcript)
        self.assertIn("Ved-AI: hello <world>", transcript)
        self.assertEqual(self.window.input.text(), "")
        self.assertEqual(self.window.status.text(), "Status: Completed")
        self.assertTrue(self.window.send.isEnabled())
        self.assertFalse(self.window.stop.isEnabled())

    def test_close_is_rejected_until_worker_has_stopped(self):
        event = QCloseEvent()
        with patch.object(self.sessions, "shutdown", return_value=False):
            self.window.closeEvent(event)
        self.assertFalse(event.isAccepted())

    def test_idle_window_can_close(self):
        event = QCloseEvent()
        self.window.closeEvent(event)
        self.assertTrue(event.isAccepted())


if __name__ == "__main__":
    unittest.main()
