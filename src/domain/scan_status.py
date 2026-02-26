"""Scan status domain model and transition validation."""

from enum import Enum


class ScanStatus(str, Enum):
    """Lifecycle states for a scan execution."""

    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


_ALLOWED_TRANSITIONS: dict[ScanStatus, set[ScanStatus]] = {
    ScanStatus.QUEUED: {ScanStatus.RUNNING, ScanStatus.FAILED},
    ScanStatus.RUNNING: {ScanStatus.COMPLETED, ScanStatus.FAILED, ScanStatus.TIMEOUT},
    ScanStatus.COMPLETED: set(),
    ScanStatus.FAILED: set(),
    ScanStatus.TIMEOUT: set(),
}


def can_transition(current: str, target: str) -> bool:
    """Return True when a status transition is valid."""
    try:
        current_status = ScanStatus(current)
        target_status = ScanStatus(target)
    except ValueError:
        return False

    return target_status in _ALLOWED_TRANSITIONS[current_status]
