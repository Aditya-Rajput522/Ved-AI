"""Explicit cloud-to-local fallback while Hermes remains primary."""

import threading

from ved_ai.domain.agent_runtime import AgentCancelled, AgentRuntimeError, AgentTimeout


class FallbackRuntime:
    def __init__(self, primary, fallback):
        self.primary = primary
        self.fallback = fallback

    def respond(self, instruction: str, cancelled: threading.Event) -> str:
        try:
            return self.primary.respond(instruction, cancelled)
        except (AgentCancelled, AgentTimeout):
            raise
        except (AgentRuntimeError, OSError) as primary_error:
            if cancelled.is_set():
                raise AgentCancelled()
            try:
                return self.fallback.respond(instruction, cancelled)
            except Exception as fallback_error:
                raise AgentRuntimeError(
                    f"Primary Hermes runtime failed; local fallback failed: {fallback_error}"
                ) from primary_error
