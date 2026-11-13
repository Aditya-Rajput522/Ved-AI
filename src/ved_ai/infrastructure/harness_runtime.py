"""Thin transport to the installed official Harness CLI, without provider logic."""

import json
import os
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError, AgentTimeout
from ved_ai.domain.browser_permission import BrowserPermissionGate


class HarnessRuntime:
    def __init__(
        self,
        root: Path | None = None,
        timeout_seconds: float = 120.0,
        browser_permission: BrowserPermissionGate | None = None,
    ):
        self.root = root or Path(__file__).resolve().parents[4] / "harness-standalone"
        self.node = self.root / "runtime/node-v24.22.2-win-x64/node.exe"
        self.cli = self.root / "node_modules/@deepseek-ai/dsh/lib/bin.js"
        self.provider_patch = self.root / "openrouter.patch.yml"
        application_root = Path(__file__).resolve().parents[3]
        self.app_patch = application_root / "integrations/harness/ved-ai.patch.yml"
        self.browser_patch = application_root / "integrations/harness/browser.patch.yml"
        self.desktop_patch = application_root / "integrations/harness/desktop.patch.yml"
        self.desktop_debug_log = application_root / "logs/harness_desktop_debug.log"
        self.browser_launcher = (
            application_root / "integrations/browser/browserbase_playwright_mcp.mjs"
        )
        self.playwright_mcp = self.root / "node_modules/@playwright/mcp/cli.js"
        self.browserbase_sdk = self.root / "node_modules/@browserbasehq/sdk/index.mjs"
        self.browser_permission = browser_permission or BrowserPermissionGate()
        if timeout_seconds <= 0:
            raise ValueError("Harness timeout must be positive.")
        self.timeout_seconds = timeout_seconds

    def initialize(self) -> None:
        """Check the existing installation; never install, fetch, or call a model."""
        if not all(p.is_file() for p in (self.node, self.cli, self.provider_patch, self.app_patch)):
            raise AgentRuntimeError("HARNESS_SETUP: The existing Harness installation is missing.")

    def approve_browser_task_once(self) -> None:
        """Allow browser tools to be exposed to exactly the next submitted task."""
        self.browser_permission.approve_once()

    @staticmethod
    def _windows_environment(name: str) -> str | None:
        if os.name != "nt":
            return None
        import winreg

        for hive, path in (
            (winreg.HKEY_CURRENT_USER, "Environment"),
            (
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            ),
        ):
            try:
                with winreg.OpenKey(hive, path) as key:
                    value, _ = winreg.QueryValueEx(key, name)
            except OSError:
                continue
            if isinstance(value, str) and value.strip():
                return value.strip()
        return None

    @staticmethod
    def _environment() -> dict[str, str]:
        names = {
            "SYSTEMROOT",
            "WINDIR",
            "COMSPEC",
            "PATH",
            "PATHEXT",
            "TEMP",
            "TMP",
            "USERPROFILE",
            "LOCALAPPDATA",
            "APPDATA",
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "ALL_PROXY",
            "NO_PROXY",
            "SSL_CERT_FILE",
            "SSL_CERT_DIR",
            "NODE_EXTRA_CA_CERTS",
            "OPENROUTER_API_KEY",
            "BROWSERBASE_API_KEY",
            "BROWSERBASE_PROJECT_ID",
            "BROWSERBASE_SESSION_TIMEOUT_SECONDS",
            "BROWSERBASE_REGION",
            "BROWSERBASE_ALLOWED_DOMAINS",
            "BROWSERBASE_CONTEXT_ID",
            "BROWSERBASE_CONTEXT_PERSIST",
        }
        env = {k: v for k, v in os.environ.items() if k.upper() in names}
        if not env.get("OPENROUTER_API_KEY"):
            value = HarnessRuntime._windows_environment("OPENROUTER_API_KEY")
            if value:
                env["OPENROUTER_API_KEY"] = value
        if not env.get("OPENROUTER_API_KEY", "").strip():
            raise AgentRuntimeError("HARNESS_AUTH: Set OPENROUTER_API_KEY in the environment.")
        env["DSH_TELEMETRY_DISABLED"] = "1"
        return env

    def _enable_browser(self, env: dict[str, str]) -> None:
        assets = (
            self.browser_patch,
            self.browser_launcher,
            self.playwright_mcp,
            self.browserbase_sdk,
        )
        if not all(path.is_file() for path in assets):
            raise AgentRuntimeError(
                "BROWSER_SETUP: The installed cloud-browser integration is incomplete."
            )
        for name in (
            "BROWSERBASE_API_KEY",
            "BROWSERBASE_PROJECT_ID",
            "BROWSERBASE_SESSION_TIMEOUT_SECONDS",
            "BROWSERBASE_REGION",
            "BROWSERBASE_ALLOWED_DOMAINS",
            "BROWSERBASE_CONTEXT_ID",
            "BROWSERBASE_CONTEXT_PERSIST",
        ):
            value = env.get(name) or self._windows_environment(name)
            if value:
                env[name] = value
        if not env.get("BROWSERBASE_API_KEY") or not env.get("BROWSERBASE_PROJECT_ID"):
            raise AgentRuntimeError(
                "BROWSER_AUTH: Set BROWSERBASE_API_KEY and BROWSERBASE_PROJECT_ID "
                "in the environment."
            )
        env.setdefault("BROWSERBASE_SESSION_TIMEOUT_SECONDS", "120")
        env["VED_AI_BROWSER_MCP_LAUNCHER"] = str(self.browser_launcher)
        env["VED_AI_HARNESS_ROOT"] = str(self.root)

    def respond(self, instruction: str, cancelled: threading.Event) -> str:
        self.initialize()
        if cancelled.is_set():
            raise AgentCancelled()
        env = self._environment()
        env["PATH"] = str(self.node.parent) + os.pathsep + env.get("PATH", "")
        patches = [self.provider_patch, self.app_patch, self.desktop_patch]
        browser_enabled = self.browser_permission.consume()
        if browser_enabled:
            self._enable_browser(env)
            patches.append(self.browser_patch)
        command = [
            str(self.node),
            str(self.cli),
            "--profile",
            "headless",
        ]
        for patch in patches:
            command.extend(("--patch", str(patch)))
        command.extend(
            (
                "--json",
                "--permission-mode",
                "workspace-write",
                "--approval-policy",
                "never",
                "-",
            )
        )
        # Own ephemeral traces only: no existing settings, memory, or history are
        # opened or deleted, and Harness does not retain raw conversations by default.
        with tempfile.TemporaryDirectory(prefix="ved-ai-harness-") as temporary:
            workspace = Path(temporary) / "workspace"
            workspace.mkdir()
            env["DSH_HOME"] = str(Path(temporary) / "home")
            try:
                process = subprocess.Popen(
                    command,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=workspace,
                    env=env,
                    text=True,
                    encoding="utf-8",
                    errors="strict",
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
            except OSError:
                raise AgentRuntimeError(
                    "HARNESS_START: Could not launch the installed runtime."
                ) from None
            deadline = time.monotonic() + self.timeout_seconds
            first = True
            try:
                while True:
                    if cancelled.is_set():
                        raise AgentCancelled()
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise AgentTimeout("HARNESS_TIMEOUT: The request exceeded its time limit.")
                    try:
                        stdout, stderr = process.communicate(
                            input=instruction if first else None, timeout=min(0.1, remaining)
                        )
                        break
                    except subprocess.TimeoutExpired:
                        first = False
            except (OSError, UnicodeError):
                raise AgentRuntimeError(
                    "HARNESS_TRANSPORT: Could not read the runtime response."
                ) from None
            finally:
                if process.poll() is None:
                    process.kill()
                    process.communicate()
            if cancelled.is_set():
                raise AgentCancelled()
            self.desktop_debug_log.parent.mkdir(parents=True, exist_ok=True)
            self.desktop_debug_log.write_text(
                "EXIT CODE: "
                + str(process.returncode)
                + "\n\nSTDERR:\n"
                + (stderr or "")
                + "\n\nSTDOUT:\n"
                + (stdout or ""),
                encoding="utf-8",
            )
            self.desktop_debug_log.parent.mkdir(parents=True, exist_ok=True)
            self.desktop_debug_log.write_text(
                "EXIT CODE: "
                + str(process.returncode)
                + "\n\nSTDERR:\n"
                + (stderr or "")
                + "\n\nSTDOUT:\n"
                + (stdout or ""),
                encoding="utf-8",
            )
            return self._final_text(
                stdout,
                process.returncode,
                required_tool_prefix="mcp__browser__" if browser_enabled else None,
            )

    @staticmethod
    def _final_text(stdout: str, exit_code: int, required_tool_prefix: str | None = None) -> str:
        try:
            events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
            finals = [e for e in events if isinstance(e, dict) and e.get("type") == "final"]
            if len(finals) != 1:
                raise ValueError()
            final = finals[0]
            reason = final.get("reason") or {}
            if not isinstance(reason, dict):
                raise ValueError()
            text = final.get("text")
            if (
                exit_code == 0
                and reason.get("kind") == "completed"
                and isinstance(text, str)
                and text.strip()
            ):
                if required_tool_prefix:
                    calls = {
                        event.get("callId")
                        for event in events
                        if isinstance(event, dict)
                        and event.get("type") == "tool_call"
                        and isinstance(event.get("tool"), str)
                        and event["tool"].startswith(required_tool_prefix)
                    }
                    completed = {
                        event.get("callId")
                        for event in events
                        if isinstance(event, dict)
                        and event.get("type") == "tool_result"
                        and event.get("status") == "completed"
                    }
                    if not calls.intersection(completed):
                        raise AgentRuntimeError(
                            "BROWSER_PROTOCOL: The agent returned without a verified "
                            "browser action."
                        )
                return text
            error = reason.get("error") or {}
            code = error.get("code") if isinstance(error, dict) else None
            if code is not None and not isinstance(code, str):
                raise ValueError()
        except AgentRuntimeError:
            raise
        except (ValueError, TypeError):
            raise AgentRuntimeError(
                "HARNESS_PROTOCOL: No valid completed response was received."
            ) from None
        messages = {
            "AUTH": "Authentication failed. Check the configured environment credential.",
            "INVALID_CREDENTIAL": "The configured environment credential is invalid.",
            "MISSING_CREDENTIAL": "The configured environment credential is missing.",
            "QUOTA": "The configured model has insufficient credits or quota.",
            "RATE_LIMIT": "The configured model is rate limited. Try again later.",
        }
        # Never forward provider diagnostics, raw prompts, credentials, or stderr.
        message = messages.get(code, "The Harness request failed or returned an empty response.")
        raise AgentRuntimeError("HARNESS_REQUEST: " + message)
