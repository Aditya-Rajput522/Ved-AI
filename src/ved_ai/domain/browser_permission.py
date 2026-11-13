"""Task-scoped permission gate for externally hosted browser tools."""

import threading


class BrowserPermissionGate:
    """Hold at most one explicit grant and consume it for the next task."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._approved = False

    def approve_once(self) -> None:
        with self._lock:
            self._approved = True

    def consume(self) -> bool:
        with self._lock:
            approved = self._approved
            self._approved = False
            return approved
