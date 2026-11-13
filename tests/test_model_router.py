import threading
from types import SimpleNamespace
from unittest.mock import patch

from ved_ai.infrastructure.model_router import ModelRouter
from ved_ai.infrastructure.ollama_runtime import OllamaRuntime


class Runtime:
    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, []

    def respond(self, instruction, cancelled, **kwargs):
        self.calls.append(instruction)
        if self.error:
            raise self.error
        return self.result


def test_desktop_task_prefers_hermes_and_preserves_context():
    cloud, local = Runtime("cloud"), Runtime("local")
    router = ModelRouter(cloud, local)
    assert router.respond("open Notepad", threading.Event()) == "cloud"
    assert cloud.calls == ["open Notepad"]
    assert router.last_decision.provider == "hermes"


def test_supported_desktop_app_commands_use_hermes():
    cloud, local = Runtime("cloud"), Runtime("local")
    router = ModelRouter(cloud, local)
    for instruction in ("Open Calculator", "Open Chrome", "Close Notepad"):
        assert router.respond(instruction, threading.Event()) == "cloud"
    assert cloud.calls == ["Open Calculator", "Open Chrome", "Close Notepad"]
    assert not local.calls


def test_non_desktop_routine_task_still_prefers_ollama():
    cloud, local = Runtime("cloud"), Runtime("local")
    router = ModelRouter(cloud, local)
    assert router.respond("summarize this note", threading.Event()) == "local"
    assert local.calls == ["summarize this note"]


def test_complex_task_prefers_hermes():
    cloud, local = Runtime("cloud"), Runtime("local")
    router = ModelRouter(cloud, local)
    assert router.respond("debug this complex Python workflow", threading.Event()) == "cloud"
    assert cloud.calls == ["debug this complex Python workflow"]


def test_provider_failure_falls_back_once():
    cloud = Runtime(error=RuntimeError("network"))
    local = Runtime("local")
    assert ModelRouter(cloud, local).respond("research this", threading.Event()) == "local"


def test_desktop_failure_does_not_fall_back_to_text_only_ollama():
    cloud = Runtime(error=RuntimeError("MCP unavailable"))
    local = Runtime("fake desktop success")
    try:
        ModelRouter(cloud, local).respond("open Notepad", threading.Event())
    except Exception as error:
        assert "Desktop execution failed in Hermes" in str(error)
    else:
        raise AssertionError("desktop requests must not fall back to Ollama")
    assert not local.calls


def test_ollama_accepts_qwen_response_field_without_exposing_analysis():
    payload = '{"analysis":"private reasoning", "response":"READY"}'
    fake_client = SimpleNamespace(
        chat=lambda **kwargs: SimpleNamespace(message=SimpleNamespace(content=payload))
    )
    with patch("ved_ai.infrastructure.ollama_runtime.Client", return_value=fake_client):
        assert OllamaRuntime().respond("reply", threading.Event()) == "READY"
