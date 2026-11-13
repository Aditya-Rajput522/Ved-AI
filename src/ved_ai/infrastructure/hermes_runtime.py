"""Thin, fail-closed transport to the installed Hermes CLI."""

import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError, AgentTimeout


class HermesRuntime:
    _desktop_markers = (
        "open notepad",
        "open calculator",
        "open chrome",
        "open explorer",
        "open paint",
        "open settings",
        "launch notepad",
        "launch calculator",
        "launch chrome",
        "launch explorer",
        "launch paint",
        "launch settings",
        "close notepad",
        "close calculator",
        "close chrome",
        "close explorer",
        "close window",
        "active window",
        "switch application",
        "desktop",
        "keyboard",
        "mouse",
        "click",
        "type into",
        "press key",
    )

    def __init__(self, hermes_root=None, hermes_home=None, workspace=None, timeout_seconds=120.0):
        self.hermes_root = hermes_root or Path(r"D:\Ved-AI\hermes-agent")
        self.hermes_home = hermes_home or Path(r"D:\Ved-AI\hermes-data")
        self.workspace = workspace or Path(__file__).resolve().parents[3]
        self.timeout_seconds = timeout_seconds
        if timeout_seconds <= 0:
            raise ValueError("Hermes timeout must be positive.")

    @property
    def launcher(self):
        return self.hermes_root / "cli.py"

    @property
    def executable(self):
        installed = sorted(
            self.hermes_home.glob("installs/*/environments/*/venv/Scripts/python.exe")
        )
        return installed[-1] if installed else None

    def initialize(self):
        os.environ["HERMES_HOME"] = str(self.hermes_home)
        if not self.launcher.is_file():
            raise AgentRuntimeError("HERMES_SETUP: The installed Hermes CLI is missing.")
        if not self.hermes_home.is_dir():
            raise AgentRuntimeError("HERMES_SETUP: The Hermes data directory is missing.")
        for required in ("config.yaml", "state.db"):
            path = self.hermes_home / required
            if not path.is_file() or not os.access(path, os.R_OK):
                raise AgentRuntimeError(f"HERMES_STORAGE: Cannot read {required}.")

    @staticmethod
    def _windows_user_environment(name: str):
        """Read a user-scoped variable without echoing its value.

        A process started before a Windows environment-variable update keeps its old
        environment block.  Hermes is launched as a child of this process, so refresh
        credential variables from HKCU when they are available.  Registry access is
        intentionally limited to the two NVIDIA settings used by this adapter.
        """
        if os.name != "nt":
            return None
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                value, _ = winreg.QueryValueEx(key, name)
            return str(value).strip() or None
        except (ImportError, OSError, TypeError, ValueError):
            return None

    def _child_environment(self):
        env = {**os.environ, "HERMES_HOME": str(self.hermes_home), "PYTHONUTF8": "1"}
        # Prefer the current user-scoped values over a stale parent-process copy.
        for name in ("NVIDIA_API_KEY", "NVIDIA_BASE_URL"):
            value = self._windows_user_environment(name)
            if value:
                env[name] = value
        return env

    @classmethod
    def _is_desktop_instruction(cls, instruction: str) -> bool:
        text = " ".join(str(instruction).casefold().split())
        return any(marker in text for marker in cls._desktop_markers)

    @staticmethod
    def _desktop_tool_contract(instruction: str) -> str:
        """Bind simple voice app commands to the named, registered MCP tool."""
        text = " ".join(str(instruction).split())
        match = re.search(
            r"\b(open|launch|close)\s+(notepad|calculator|chrome|explorer|paint|settings)\b",
            text,
            re.I,
        )
        if not match:
            return instruction
        verb, app = match.group(1).casefold(), match.group(2).casefold()
        tool = "close_application" if verb == "close" else "open_application"
        parameter = "application_name"
        return (
            f"Use the registered desktop MCP tool mcp__desktop__{tool} now with "
            f'{parameter}="{app}". Do not use terminal or shell tools. Wait for and trust '
            "the tool result; report success only if it confirms the application/window action. "
            f"Original user request: {instruction}"
        )

    @staticmethod
    def _tool_result_is_failure(event: dict) -> bool:
        """Detect MCP failures even when the host reports a zero exit code."""
        if event.get("is_error") is True or event.get("error"):
            return True
        value = event.get("output", event.get("result", event.get("text", "")))
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        text = str(value).casefold()
        return any(
            marker in text
            for marker in (
                "not allowlisted",
                "not found",
                "failed",
                "failure",
                "denied",
                "timed out",
                "timeout",
                "invalid",
                "unavailable",
                "outside",
                "permission error",
                "error:",
            )
        )

    @staticmethod
    def _final_text(stdout, exit_code, progress=None, require_tool_result=False):
        events = []
        non_json_lines = []
        for line in stdout.splitlines():
            line_str = line.strip()
            if not line_str:
                continue
            if line_str.startswith("{") and line_str.endswith("}"):
                try:
                    events.append(json.loads(line_str))
                    continue
                except (json.JSONDecodeError, TypeError):
                    pass
            non_json_lines.append(line_str)
        if not events:
            detail = f": {non_json_lines[-1]}" if non_json_lines else "."
            raise AgentRuntimeError(f"HERMES_PROTOCOL: Invalid JSONL response{detail}")
        if progress is not None:
            for event in events:
                if not isinstance(event, dict):
                    continue
                if event.get("type") == "tool_use":
                    progress(f"Tool started: {event.get('name', 'desktop tool')}")
                elif event.get("type") == "tool_result":
                    progress(f"Tool completed: {event.get('name', 'desktop tool')}")
                elif event.get("type") == "text" and event.get("text"):
                    progress("Hermes is responding…")
        tool_results = [
            event
            for event in events
            if isinstance(event, dict) and event.get("type") == "tool_result"
        ]
        if require_tool_result and not tool_results:
            raise AgentRuntimeError(
                "HERMES_PROTOCOL: Desktop request completed without an MCP tool result."
            )
        if any(HermesRuntime._tool_result_is_failure(event) for event in tool_results):
            raise AgentRuntimeError("HERMES_TOOL: Desktop MCP execution failed.")
        result = next(
            (e for e in reversed(events) if isinstance(e, dict) and e.get("type") == "result"), None
        )
        if not isinstance(result, dict):
            detail = f" ({non_json_lines[-1]})" if non_json_lines else ""
            raise AgentRuntimeError(f"HERMES_PROTOCOL: No final result was received{detail}.")
        text = result.get("text")
        if exit_code == 0 and isinstance(text, str) and text.strip() and not result.get("error"):
            return text.strip()
        err_msg = result.get("error") or (
            non_json_lines[-1] if non_json_lines else "Hermes could not complete the request."
        )
        raise AgentRuntimeError(f"HERMES_REQUEST: {err_msg}")

    def respond(self, instruction: str, cancelled: threading.Event, progress=None) -> str:
        self.initialize()
        if cancelled.is_set():
            raise AgentCancelled()
        query = (
            self._desktop_tool_contract(instruction)
            if self._is_desktop_instruction(instruction)
            else instruction
        )
        command = [
            *(
                [str(self.executable), str(self.launcher)]
                if self.executable
                else [sys.executable, str(self.launcher)]
            ),
            "--query",
            query,
            "--output_format",
            "stream-json",
            "--quiet",
            "--in",
            str(self.workspace),
        ]
        # Do not pass ``--toolsets desktop`` here. ``desktop`` is the MCP
        # server name, not a Hermes toolset; overriding the configured CLI
        # toolset with it produces a session with no tools. The normal CLI
        # configuration discovers the registered desktop MCP server while
        # retaining Hermes' safety/tool policy.
        env = self._child_environment()
        process = subprocess.Popen(
            command,
            cwd=str(self.hermes_root),
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        deadline = time.monotonic() + self.timeout_seconds
        try:
            while True:
                if cancelled.is_set():
                    raise AgentCancelled()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise AgentTimeout("HERMES_TIMEOUT: The request exceeded its time limit.")
                try:
                    stdout, _ = process.communicate(input=None, timeout=min(0.1, remaining))
                    break
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()
        if cancelled.is_set():
            raise AgentCancelled()
        return self._final_text(
            stdout,
            process.returncode,
            progress=progress,
            require_tool_result=self._is_desktop_instruction(instruction),
        )
