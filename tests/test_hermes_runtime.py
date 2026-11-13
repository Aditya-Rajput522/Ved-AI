import json
import os
import subprocess
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError
from ved_ai.infrastructure.hermes_runtime import HermesRuntime


class HermesRuntimeTests(unittest.TestCase):
    def test_final_text_accepts_terminal_result(self):
        payload = json.dumps({"type": "result", "exit_code": 0, "text": "done"})
        self.assertEqual(HermesRuntime._final_text(payload, 0), "done")

    def test_desktop_result_requires_successful_mcp_tool_result(self):
        payload = "\n".join(
            [
                json.dumps(
                    {
                        "type": "tool_result",
                        "name": "open_application",
                        "is_error": False,
                        "output": "Application opened successfully.",
                    }
                ),
                json.dumps({"type": "result", "exit_code": 0, "text": "opened"}),
            ]
        )
        self.assertEqual(HermesRuntime._final_text(payload, 0, require_tool_result=True), "opened")

    def test_desktop_result_rejects_text_only_success(self):
        payload = json.dumps({"type": "result", "exit_code": 0, "text": "opened"})
        with self.assertRaisesRegex(AgentRuntimeError, "without an MCP tool result"):
            HermesRuntime._final_text(payload, 0, require_tool_result=True)

    def test_desktop_result_rejects_mcp_failure_with_zero_process_exit(self):
        payload = "\n".join(
            [
                json.dumps(
                    {
                        "type": "tool_result",
                        "name": "open_application",
                        "is_error": False,
                        "output": "Application not allowlisted.",
                    }
                ),
                json.dumps({"type": "result", "exit_code": 0, "text": "opened"}),
            ]
        )
        with self.assertRaisesRegex(AgentRuntimeError, "MCP execution failed"):
            HermesRuntime._final_text(payload, 0, require_tool_result=True)

    def test_invalid_protocol_is_rejected(self):
        with self.assertRaisesRegex(AgentRuntimeError, "Invalid JSONL"):
            HermesRuntime._final_text("not json", 0)

    def test_command_uses_supported_query_file_stream_json_interface(self):
        runtime = HermesRuntime(Path.cwd(), Path.cwd(), Path.cwd())
        with (
            patch.object(runtime, "initialize"),
            patch("ved_ai.infrastructure.hermes_runtime.subprocess.Popen") as popen,
        ):
            child = popen.return_value
            child.communicate.return_value = (json.dumps({"type": "result", "text": "ok"}), "")
            child.poll.return_value = 0
            child.returncode = 0
            self.assertEqual(runtime.respond("private prompt", threading.Event()), "ok")
            command = popen.call_args.args[0]
            self.assertIn("private prompt", command)
            self.assertIn("--output_format", command)
            self.assertIn("stream-json", command)

    def test_desktop_instruction_uses_configured_mcp_registry(self):
        runtime = HermesRuntime(Path.cwd(), Path.cwd(), Path.cwd())
        with (
            patch.object(runtime, "initialize"),
            patch("ved_ai.infrastructure.hermes_runtime.subprocess.Popen") as popen,
        ):
            child = popen.return_value
            child.communicate.return_value = (
                "\n".join(
                    [
                        json.dumps(
                            {
                                "type": "tool_result",
                                "name": "open_application",
                                "is_error": False,
                                "output": "Application opened successfully.",
                            }
                        ),
                        json.dumps({"type": "result", "text": "opened"}),
                    ]
                ),
                "",
            )
            child.poll.return_value = 0
            child.returncode = 0
            self.assertEqual(runtime.respond("Open Calculator", threading.Event()), "opened")
            command = popen.call_args.args[0]
            self.assertNotIn("desktop", command)
            self.assertTrue(any("mcp__desktop__open_application" in item for item in command))
            self.assertTrue(any('application_name="calculator"' in item for item in command))

    def test_cancellation_kills_child(self):
        runtime = HermesRuntime(Path.cwd(), Path.cwd(), Path.cwd())
        cancelled = threading.Event()
        with (
            patch.object(runtime, "initialize"),
            patch("ved_ai.infrastructure.hermes_runtime.subprocess.Popen") as popen,
        ):
            child = popen.return_value
            child.poll.return_value = None

            def communicate(**kwargs):
                if not cancelled.is_set():
                    cancelled.set()
                    raise subprocess.TimeoutExpired("hermes", 0.1)
                return "", ""

            child.communicate.side_effect = communicate
            with self.assertRaises(AgentCancelled):
                runtime.respond("stop", cancelled)
            child.kill.assert_called_once()

    def test_child_environment_refreshes_windows_user_credentials(self):
        runtime = HermesRuntime(Path.cwd(), Path.cwd(), Path.cwd())
        runtime._windows_user_environment = staticmethod(
            lambda name: {
                "NVIDIA_API_KEY": "nvapi-test",
                "NVIDIA_BASE_URL": "https://example.test/v1",
            }.get(name)
        )
        with patch.dict(os.environ, {"NVIDIA_API_KEY": "stale"}, clear=False):
            env = runtime._child_environment()
        self.assertEqual(env["NVIDIA_API_KEY"], "nvapi-test")
        self.assertEqual(env["NVIDIA_BASE_URL"], "https://example.test/v1")


if __name__ == "__main__":
    unittest.main()
