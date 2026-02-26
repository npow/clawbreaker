"""Thread-safe in-process repository for scans and reports."""

from __future__ import annotations

from threading import RLock
from typing import Optional

from ..domain.scan_status import ScanStatus, can_transition
from ..models.execution import TestExecution
from ..models.report import VulnerabilityReport


class ExecutionRepository:
    """Repository abstraction for active scan state and generated reports."""

    def __init__(self) -> None:
        self._lock = RLock()
        self._executions: dict[str, TestExecution] = {}
        self._reports: dict[str, VulnerabilityReport] = {}
        self._status_by_execution: dict[str, str] = {}

    def upsert_execution(self, execution: TestExecution) -> None:
        """Insert or update execution state with transition validation."""
        with self._lock:
            existing_status = self._status_by_execution.get(execution.execution_id)
            if existing_status and existing_status != execution.status:
                if not can_transition(existing_status, execution.status):
                    raise ValueError(
                        f"Invalid status transition: {existing_status} -> {execution.status}"
                    )
            self._executions[execution.execution_id] = execution
            self._status_by_execution[execution.execution_id] = execution.status

    def get_execution(self, execution_id: str) -> Optional[TestExecution]:
        with self._lock:
            return self._executions.get(execution_id)

    def set_execution_status(self, execution_id: str, status: ScanStatus) -> Optional[TestExecution]:
        """Update execution status when transition is valid."""
        with self._lock:
            execution = self._executions.get(execution_id)
            if execution is None:
                return None

            current_status = self._status_by_execution.get(execution_id, execution.status)
            if current_status != status.value and not can_transition(current_status, status.value):
                raise ValueError(f"Invalid status transition: {current_status} -> {status.value}")

            execution.status = status.value
            self._status_by_execution[execution.execution_id] = execution.status
            return execution

    def upsert_report(self, execution_id: str, report: VulnerabilityReport) -> None:
        with self._lock:
            self._reports[execution_id] = report

    def get_report(self, execution_id: str) -> Optional[VulnerabilityReport]:
        with self._lock:
            return self._reports.get(execution_id)


_repository: Optional[ExecutionRepository] = None


def get_repository() -> ExecutionRepository:
    """Return application singleton repository."""
    global _repository
    if _repository is None:
        _repository = ExecutionRepository()
    return _repository
