"""Launch the official Hermes Desktop surface without recreating its UI."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from ved_ai.domain.agent_runtime import AgentRuntimeError


class HermesDesktopLauncher:
    def __init__(self, hermes_root=None, hermes_home=None, workspace=None):
        self.hermes_root = Path(hermes_root or r"D:\Ved-AI\hermes-agent")
        self.hermes_home = Path(hermes_home or r"D:\Ved-AI\hermes-data")
        self.workspace = Path(workspace or Path(__file__).resolve().parents[3])

    @property
    def launcher(self) -> Path:
        configured = os.environ.get("VED_AI_HERMES_LAUNCHER", "").strip()
        if configured:
            return Path(configured)
        return self.hermes_home / "bin" / "hermes.exe"

    def command(self) -> list[str]:
        if not self.launcher.is_file():
            raise AgentRuntimeError(
                "HERMES_DESKTOP: Official Hermes Desktop is not installed. "
                "Install/build it with `hermes desktop`, then relaunch Ved-AI."
            )
        return [
            str(self.launcher),
            "desktop",
            "--hermes-root",
            str(self.hermes_root),
            "--cwd",
            str(self.workspace),
        ]

    def launch(self) -> int:
        env = {**os.environ, "HERMES_HOME": str(self.hermes_home)}
        if os.name == "nt":
            try:
                import winreg

                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                    for name in ("NVIDIA_API_KEY", "NVIDIA_BASE_URL"):
                        value, _ = winreg.QueryValueEx(key, name)
                        if str(value).strip():
                            env[name] = str(value).strip()
            except (ImportError, OSError, TypeError, ValueError):
                pass
        process = subprocess.Popen(self.command(), cwd=str(self.hermes_root), env=env)
        return process.pid
