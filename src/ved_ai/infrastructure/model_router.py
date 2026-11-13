"""Task-based cloud/local routing around the existing Hermes and Ollama runtimes."""

from __future__ import annotations

import threading
from dataclasses import dataclass

from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError, AgentTimeout


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    provider: str
    reason: str


class ModelRouter:
    """Select a provider without creating a second orchestration loop.

    Routine, privacy-sensitive and explicit-local requests use Ollama. Complex
    requests use Hermes/NVIDIA. A failed provider can fall back once while the
    original instruction and cancellation event are preserved.
    """

    _complex_markers = (
        "debug",
        "implement",
        "refactor",
        "research",
        "analyze",
        "multi-step",
        "complex",
        "document",
        "plan",
        "code",
        "deep",
        "compare",
    )
    _local_markers = (
        "simple",
        "summarize",
        "summary",
        "what time",
        "close window",
        "local only",
        "offline",
    )
    # Desktop actions must reach Hermes because the installed Hermes CLI owns
    # the registered desktop MCP toolset.  Ollama is intentionally text-only.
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

    def __init__(self, hermes, ollama, *, cloud_available=True, memory=None):
        self.hermes = hermes
        self.ollama = ollama
        self.cloud_available = cloud_available
        self.memory = memory
        self.last_decision: RoutingDecision | None = None

    def decide(self, instruction: str) -> RoutingDecision:
        text = instruction.casefold()
        if any(marker in text for marker in self._desktop_markers):
            return RoutingDecision("hermes", "desktop action requires registered Hermes tools")
        if any(marker in text for marker in self._local_markers):
            return RoutingDecision("ollama", "routine or explicitly local task")
        if any(marker in text for marker in self._complex_markers) or len(text.split()) > 24:
            return RoutingDecision("hermes", "complex or multi-step task")
        return RoutingDecision("ollama", "short routine task")

    def set_cloud_available(self, available: bool) -> None:
        """Update network/quota health without replacing the active session."""
        self.cloud_available = bool(available)

    def respond(self, instruction: str, cancelled: threading.Event, progress=None) -> str:
        if cancelled.is_set():
            raise AgentCancelled()
        decision = self.decide(instruction)
        self.last_decision = decision
        desktop_request = any(marker in instruction.casefold() for marker in self._desktop_markers)
        if progress:
            progress(f"Routing to {decision.provider}: {decision.reason}")
        context = instruction
        if self.memory is not None:
            matches = self.memory.search(instruction, limit=3)
            if matches:
                context = (
                    "Relevant remembered context:\n"
                    + "\n".join(f"- {item['key']}: {item['value']}" for item in matches)
                    + "\n\nUser request: "
                    + instruction
                )
        # Desktop work is not safely degradable to a text-only model.
        preferred = (
            self.hermes
            if decision.provider == "hermes" and (self.cloud_available or desktop_request)
            else self.ollama
        )
        fallback = self.ollama if preferred is self.hermes else self.hermes
        try:
            return _respond(preferred, context, cancelled, progress)
        except (AgentCancelled, AgentTimeout):
            raise
        except (AgentRuntimeError, OSError, RuntimeError) as primary_error:
            if cancelled.is_set():
                raise AgentCancelled()
            if desktop_request:
                raise AgentRuntimeError(
                    f"Desktop execution failed in Hermes: {primary_error}"
                ) from primary_error
            if progress:
                progress("Preferred provider unavailable; trying the alternate provider.")
            try:
                return _respond(fallback, context, cancelled, progress)
            except (AgentCancelled, AgentTimeout):
                raise
            except Exception as fallback_error:
                raise AgentRuntimeError(
                    f"Model routing failed after provider fallback: {fallback_error}"
                ) from primary_error


def _respond(runtime, instruction, cancelled, progress):
    if progress is not None:
        try:
            return runtime.respond(instruction, cancelled, progress=progress)
        except TypeError as error:
            if "progress" not in str(error):
                raise
    return runtime.respond(instruction, cancelled)
