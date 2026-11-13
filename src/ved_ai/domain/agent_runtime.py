"""Application-owned runtime port; no UI, provider SDK, or Harness types."""

import threading
from typing import Protocol


class AgentRuntime(Protocol):
    def respond(self, instruction: str, cancelled: threading.Event) -> str:
        """Return final assistant text or raise a safe runtime error."""
        ...


class AgentRuntimeError(RuntimeError):
    """Safe diagnostic suitable for application display and redacted logging."""


class AgentTimeout(AgentRuntimeError):
    pass


class AgentCancelled(AgentRuntimeError):
    pass
