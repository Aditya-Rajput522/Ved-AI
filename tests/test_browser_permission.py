import unittest

from ved_ai.application.session_manager import SessionManager
from ved_ai.domain.browser_permission import BrowserPermissionGate


class ApprovingRuntime:
    def __init__(self):
        self.approvals = 0

    def approve_browser_task_once(self):
        self.approvals += 1

    def respond(self, instruction, cancelled):
        raise AssertionError("not used")


class BrowserPermissionTests(unittest.TestCase):
    def test_gate_consumes_each_grant_exactly_once(self):
        gate = BrowserPermissionGate()
        self.assertFalse(gate.consume())
        gate.approve_once()
        self.assertTrue(gate.consume())
        self.assertFalse(gate.consume())

    def test_existing_approval_action_grants_next_browser_task(self):
        runtime = ApprovingRuntime()
        sessions = SessionManager(runtime)
        messages = []
        sessions.assistant_message.connect(messages.append)

        sessions.approve_demo_request()

        self.assertEqual(runtime.approvals, 1)
        self.assertIn("next task only", messages[0])

    def test_non_browser_runtime_fails_closed(self):
        runtime = object()
        sessions = SessionManager(runtime)
        messages = []
        sessions.assistant_message.connect(messages.append)

        sessions.approve_demo_request()

        self.assertEqual(messages, ["This runtime does not provide browser tools."])


if __name__ == "__main__":
    unittest.main()
