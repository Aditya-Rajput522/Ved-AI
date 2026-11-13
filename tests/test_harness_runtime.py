import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from ved_ai.application.session_manager import TaskRunner
from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError, AgentTimeout
from ved_ai.infrastructure.harness_runtime import HarnessRuntime

REAL_POPEN = subprocess.Popen


def final(text="Hello! \U0001f60a", kind="completed", **extra):
    return json.dumps({"type": "final", "reason": {"kind": kind, **extra}, "text": text})


def browser_result(text="Example Domain"):
    return "\n".join(
        (
            json.dumps(
                {
                    "type": "tool_call",
                    "callId": "browser-1",
                    "tool": "mcp__browser__browser_navigate",
                    "input": {"url": "https://example.com"},
                }
            ),
            json.dumps(
                {
                    "type": "tool_result",
                    "callId": "browser-1",
                    "status": "completed",
                    "result": "Example Domain",
                }
            ),
            final(text),
        )
    )


class HarnessRuntimeTests(unittest.TestCase):
    def setUp(self):
        # The managed runner denies ACL operations in the system temp root.
        # Keep this disposable fixture inside the writable project workspace so
        # the tests exercise HarnessRuntime rather than Windows temp cleanup.
        temporary = tempfile.TemporaryDirectory(dir=str(Path.cwd()))
        self.addCleanup(temporary.cleanup)
        self.runtime = HarnessRuntime(Path(temporary.name))
        for path in (self.runtime.node, self.runtime.cli, self.runtime.provider_patch):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        environment = patch.object(
            self.runtime, "_environment", return_value={"OPENROUTER_API_KEY": "dummy-key"}
        )
        environment.start()
        self.addCleanup(environment.stop)
        popen = patch("ved_ai.infrastructure.harness_runtime.subprocess.Popen")
        self.popen = popen.start()
        self.addCleanup(popen.stop)
        self.process = self.popen.return_value
        self.process.communicate.return_value = (final(), "")
        self.process.returncode = 0
        self.process.poll.return_value = 0

    def test_initializes_existing_installation_without_starting_process(self):
        self.runtime.initialize()
        self.popen.assert_not_called()

    def test_unicode_response_uses_stdin_and_cleans_only_its_temporary_home(self):
        answer = self.runtime.respond("private prompt", threading.Event())
        self.assertEqual(answer, "Hello! \U0001f60a")
        command = self.popen.call_args.args[0]
        self.assertNotIn("private prompt", command)
        self.assertNotIn("dummy-key", command)
        self.assertEqual(command[-1], "-")
        self.assertEqual(self.process.communicate.call_args.kwargs["input"], "private prompt")
        home = Path(self.popen.call_args.kwargs["env"]["DSH_HOME"])
        self.assertFalse(home.parent.exists())
        self.assertEqual(self.popen.call_args.kwargs["encoding"], "utf-8")

    def test_browser_tools_are_absent_without_explicit_approval(self):
        self.runtime.respond("ordinary chat", threading.Event())

        command = self.popen.call_args.args[0]
        self.assertNotIn(str(self.runtime.browser_patch), command)

    def test_browser_approval_is_one_task_and_forwards_no_secrets_in_arguments(self):
        for path in (
            self.runtime.browser_patch,
            self.runtime.browser_launcher,
            self.runtime.playwright_mcp,
            self.runtime.browserbase_sdk,
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        self.runtime._environment = Mock(
            return_value={
                "OPENROUTER_API_KEY": "openrouter-secret",
                "BROWSERBASE_API_KEY": "browserbase-secret",
                "BROWSERBASE_PROJECT_ID": "project-id",
            }
        )
        self.runtime.approve_browser_task_once()
        self.process.communicate.return_value = (browser_result(), "")

        self.runtime.respond("browse example.com", threading.Event())

        first_command = self.popen.call_args.args[0]
        first_environment = self.popen.call_args.kwargs["env"]
        self.assertIn(str(self.runtime.browser_patch), first_command)
        self.assertNotIn("browserbase-secret", first_command)
        self.assertEqual(first_environment["BROWSERBASE_API_KEY"], "browserbase-secret")
        self.assertEqual(first_environment["BROWSERBASE_SESSION_TIMEOUT_SECONDS"], "120")

        self.runtime.respond("ordinary follow-up", threading.Event())
        second_command = self.popen.call_args.args[0]
        self.assertNotIn(str(self.runtime.browser_patch), second_command)

    def test_approved_browser_task_requires_completed_browser_tool_evidence(self):
        with self.assertRaisesRegex(AgentRuntimeError, "BROWSER_PROTOCOL"):
            HarnessRuntime._final_text(
                final("I browsed it."), 0, required_tool_prefix="mcp__browser__"
            )

        self.assertEqual(
            HarnessRuntime._final_text(browser_result(), 0, required_tool_prefix="mcp__browser__"),
            "Example Domain",
        )

    def test_approved_browser_task_fails_closed_without_cloud_credentials(self):
        for path in (
            self.runtime.browser_patch,
            self.runtime.browser_launcher,
            self.runtime.playwright_mcp,
            self.runtime.browserbase_sdk,
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        self.runtime.approve_browser_task_once()

        with patch.object(self.runtime, "_windows_environment", return_value=None):
            with self.assertRaisesRegex(AgentRuntimeError, "BROWSER_AUTH"):
                self.runtime.respond("browse example.com", threading.Event())
        self.popen.assert_not_called()

    def test_provider_error_is_safe_and_reaches_application_error_signal(self):
        self.process.returncode = 1
        self.process.communicate.return_value = (
            final("", "error", error={"code": "AUTH", "message": "dummy-key private prompt"}),
            "dummy-key private prompt",
        )
        worker = TaskRunner("private prompt", self.runtime)
        statuses, failures = [], []
        worker.status_changed.connect(statuses.append)
        worker.failed.connect(failures.append)
        worker.run()
        self.assertEqual(statuses, ["Running", "Failed"])
        self.assertIn("Authentication failed", failures[0])
        self.assertNotIn("dummy-key", failures[0])
        self.assertNotIn("private prompt", failures[0])
        self.popen.assert_called_once()

    def test_timeout_kills_and_reaps_process_and_reaches_application(self):
        self.process.poll.return_value = None
        self.process.communicate.side_effect = [subprocess.TimeoutExpired("dsh", 0.1), ("", "")]
        worker = TaskRunner("test", self.runtime)
        failures = []
        worker.failed.connect(failures.append)
        with patch("ved_ai.infrastructure.harness_runtime.time.monotonic", side_effect=[0, 0, 121]):
            worker.run()
        self.assertIn("HARNESS_TIMEOUT", failures[0])
        self.process.kill.assert_called_once()

    def test_timeout_is_typed_at_adapter_boundary(self):
        self.process.poll.return_value = None
        self.process.communicate.return_value = ("", "")
        with patch("ved_ai.infrastructure.harness_runtime.time.monotonic", side_effect=[0, 121]):
            with self.assertRaises(AgentTimeout):
                self.runtime.respond("test", threading.Event())
        self.process.kill.assert_called_once()

    def test_cancel_during_request_kills_and_reaps_process(self):
        cancelled = threading.Event()
        self.process.poll.return_value = None

        def communicate(**kwargs):
            if "input" in kwargs:
                cancelled.set()
                raise subprocess.TimeoutExpired("dsh", 0.1)
            return "", ""

        self.process.communicate.side_effect = communicate
        with self.assertRaises(AgentCancelled):
            self.runtime.respond("test", cancelled)
        self.process.kill.assert_called_once()

    def test_missing_installation_is_clean_error(self):
        self.runtime.node = Path("missing-runtime-node")
        with self.assertRaisesRegex(AgentRuntimeError, "HARNESS_SETUP"):
            self.runtime.respond("test", threading.Event())
        self.popen.assert_not_called()

    def test_invalid_or_incomplete_protocol_never_succeeds(self):
        for text, code in (("not JSON", 0), ("{}", 0), (final(""), 0), (final(), 1)):
            with self.subTest(text=text):
                with self.assertRaises(AgentRuntimeError):
                    HarnessRuntime._final_text(text, code)

    def test_missing_environment_key_reaches_application_cleanly(self):
        self.runtime._environment = Mock(
            side_effect=AgentRuntimeError("HARNESS_AUTH: Missing credential.")
        )
        with self.assertRaisesRegex(AgentRuntimeError, "HARNESS_AUTH"):
            self.runtime.respond("test", threading.Event())
        self.popen.assert_not_called()

    def test_real_child_is_reaped_on_timeout(self):
        children = []

        def launch(command, **kwargs):
            child = REAL_POPEN(
                [sys.executable, "-c", "import sys,time; sys.stdin.read(); time.sleep(30)"],
                **kwargs,
            )
            children.append(child)
            return child

        self.popen.side_effect = launch
        self.runtime.timeout_seconds = 0.2
        with self.assertRaises(AgentTimeout):
            self.runtime.respond("test", threading.Event())
        self.assertIsNotNone(children[0].poll())

    def test_real_child_is_reaped_on_stop(self):
        children = []

        def launch(command, **kwargs):
            child = REAL_POPEN(
                [sys.executable, "-c", "import sys,time; sys.stdin.read(); time.sleep(30)"],
                **kwargs,
            )
            children.append(child)
            return child

        self.popen.side_effect = launch
        cancelled = threading.Event()
        timer = threading.Timer(0.2, cancelled.set)
        timer.start()
        self.addCleanup(timer.cancel)
        with self.assertRaises(AgentCancelled):
            self.runtime.respond("test", cancelled)
        self.assertIsNotNone(children[0].poll())


if __name__ == "__main__":
    unittest.main()
