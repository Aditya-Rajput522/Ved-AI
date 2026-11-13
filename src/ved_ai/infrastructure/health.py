"""Redacted, read-only health reporting for Ved-AI background components."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path


def _state(ok: bool | None) -> str:
    return "READY" if ok is True else "ERROR" if ok is False else "NOT_TESTED"


def collect_health(*, hermes_home=None, service_pid_file=None, router=None):
    home = Path(hermes_home or os.environ.get("HERMES_HOME", r"D:\Ved-AI\hermes-data"))
    pid_file = Path(
        service_pid_file or Path(__file__).resolve().parents[3] / "logs" / "ved-ai-wake.pid"
    )
    report = {
        "ved_ai": {"state": "READY", "package": "installed"},
        "hermes_storage": {
            "state": _state((home / "config.yaml").is_file() and (home / "state.db").is_file())
        },
        "nvidia_credentials": {
            "state": "READY" if os.environ.get("NVIDIA_API_KEY") else "NOT_TESTED"
        },
        "ollama": {"state": "NOT_TESTED", "models": []},
        "wake_word_service": {"state": "READY" if pid_file.is_file() else "ERROR"},
        "startup": {"state": "NOT_TESTED"},
        "model_router": {"state": "READY" if router is not None else "NOT_TESTED"},
    }
    try:
        host = os.environ.get("VED_AI_OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
        with urllib.request.urlopen(f"{host}/api/tags", timeout=2) as response:
            payload = json.load(response)
        models = payload.get("models", []) if isinstance(payload, dict) else []
        names = [m.get("name") for m in models if isinstance(m, dict) and m.get("name")]
        report["ollama"] = {"state": "READY" if names else "DEGRADED", "models": names}
    except Exception:
        report["ollama"]["state"] = "ERROR"
    if router is not None and router.last_decision is not None:
        report["model_router"]["provider"] = router.last_decision.provider
        report["model_router"]["reason"] = router.last_decision.reason
    return report
