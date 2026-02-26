"""Domain models and rules."""

from .scan_status import ScanStatus, can_transition

__all__ = ["ScanStatus", "can_transition"]
