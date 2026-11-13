from dataclasses import dataclass
from enum import StrEnum


class TaskStatus(StrEnum):
    IDLE = "Idle"
    RUNNING = "Running"
    PAUSED = "Paused"
    WAITING_APPROVAL = "Waiting for approval"
    COMPLETED = "Completed"
    STOPPED = "Stopped"
    FAILED = "Failed"


@dataclass(frozen=True, slots=True)
class TaskResult:
    status: TaskStatus
    message: str
