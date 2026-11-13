
import threading
import inspect

from PySide6.QtCore import QObject, QThread, Signal

from ved_ai.domain.task import TaskStatus
from ved_ai.infrastructure.ollama_runtime import OllamaRuntime


class TaskRunner(QThread):
    status_changed = Signal(str)
    progress = Signal(str)
    reply_ready = Signal(str)
    failed = Signal(str)

    def __init__(self, instruction: str, runtime=None):
        super().__init__()
        self.instruction = instruction
        self.runtime = runtime or OllamaRuntime()
        self._stop_event = threading.Event()

    def stop(self):
        self._stop_event.set()

    def run(self):
        try:
            self.status_changed.emit(TaskStatus.RUNNING.value)

            if self._stop_event.is_set():
                self.status_changed.emit(TaskStatus.STOPPED.value)
                return

            self.progress.emit("Ved-AI is responding...")
            respond = self.runtime.respond
            if "progress" in inspect.signature(respond).parameters:
                answer = respond(self.instruction, self._stop_event, progress=self.progress.emit)
            else:
                answer = respond(self.instruction, self._stop_event)

            if self._stop_event.is_set():
                self.status_changed.emit(TaskStatus.STOPPED.value)
                self.reply_ready.emit("Task stopped.")
                return
            if not answer:
                raise RuntimeError("The configured runtime returned an empty answer.")

            self.status_changed.emit(TaskStatus.COMPLETED.value)
            self.reply_ready.emit(answer)

        except Exception as exc:
            if self._stop_event.is_set():
                self.status_changed.emit(TaskStatus.STOPPED.value)
                self.reply_ready.emit("Task stopped.")
                return
            self.status_changed.emit(TaskStatus.FAILED.value)
            self.failed.emit(f"{type(exc).__name__}: {exc}")


class SessionManager(QObject):
    status_changed = Signal(str)
    progress = Signal(str)
    assistant_message = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, runtime=None):
        super().__init__()
        self.runtime = runtime or OllamaRuntime()
        self._runner = None
        self.last_error: str | None = None

    def submit_instruction(self, instruction: str) -> bool:
        if self._runner is not None and self._runner.isRunning():
            self.error_occurred.emit(
                "A task is already running. Stop it before starting another."
            )
            return False

        instruction = instruction.strip()
        if not instruction:
            return False

        self.last_error = None
        self._runner = TaskRunner(instruction, self.runtime)
        self._runner.status_changed.connect(self.status_changed)
        self._runner.progress.connect(self.progress)
        self._runner.reply_ready.connect(self.assistant_message)
        self._runner.failed.connect(self._on_failure)
        self._runner.start()
        return True

    def pause_task(self):
        return None

    def resume_task(self):
        return None

    def stop_task(self):
        if self._runner is not None and self._runner.isRunning():
            self._runner.stop()

    def approve_demo_request(self):
        approve = getattr(self.runtime, "approve_browser_task_once", None)
        if callable(approve):
            approve()
            self.assistant_message.emit("Browser approval granted for the next task only.")
        else:
            self.assistant_message.emit("This runtime does not provide browser tools.")

    def shutdown(self):
        if self._runner is not None and self._runner.isRunning():
            self._runner.stop()
            return bool(self._runner.wait(10000))
        return True

    def _on_failure(self, message: str):
        self.last_error = message
        self.error_occurred.emit(message)
