"""Application orchestration for scan lifecycle."""

from __future__ import annotations

import logging
import traceback
import uuid
from datetime import datetime
from typing import Any, Optional

from fastapi import BackgroundTasks

from ..analyzer import ScanAnalyzer
from ..domain.scan_status import ScanStatus
from ..models.execution import TestExecution
from ..reporter import ReportGenerator
from ..utils.exceptions import SandboxError
from .repository import ExecutionRepository, get_repository

logger = logging.getLogger(__name__)


class ScanOrchestrator:
    """Coordinates scan submission, execution, and report generation."""

    def __init__(self, repository: Optional[ExecutionRepository] = None) -> None:
        self.repository = repository or get_repository()

    def submit_scan(
        self,
        source_type: str,
        source: str,
        options: Optional[dict[str, Any]],
        background_tasks: BackgroundTasks,
    ) -> str:
        execution_id = str(uuid.uuid4())
        execution = TestExecution(
            execution_id=execution_id,
            skill_id="",
            skill_name="",
            start_time=None,
            status=ScanStatus.QUEUED.value,
        )
        self.repository.upsert_execution(execution)

        analyzer = ScanAnalyzer()
        background_tasks.add_task(self.run_scan, analyzer, execution_id, source_type, source, options)
        return execution_id

    def run_scan(
        self,
        analyzer: ScanAnalyzer,
        execution_id: str,
        source_type: str,
        source: str,
        options: Optional[dict[str, Any]],
    ) -> None:
        """Execute scan and persist lifecycle state."""
        try:
            logger.info("starting scan execution_id=%s source=%s", execution_id, source)

            scan_options = dict(options or {})
            scan_options["execution_id"] = execution_id

            def update_execution(execution: TestExecution) -> None:
                self.repository.upsert_execution(execution)

            scan_options["update_execution_callback"] = update_execution
            self.repository.set_execution_status(execution_id, ScanStatus.RUNNING)

            execution = analyzer.analyze_skill(source_type, source, scan_options)
            self.repository.upsert_execution(execution)

            if execution.status == ScanStatus.COMPLETED.value:
                reporter = ReportGenerator()
                report = reporter.generate_report(execution)
                self.repository.upsert_report(execution_id, report)
                logger.info("scan completed execution_id=%s", execution_id)
        except Exception as exc:
            logger.error("scan failed execution_id=%s err=%s", execution_id, exc)
            logger.debug("scan traceback execution_id=%s\n%s", execution_id, traceback.format_exc())

            execution = self.repository.get_execution(execution_id)
            if execution is None:
                execution = TestExecution(
                    execution_id=execution_id,
                    skill_id="",
                    skill_name="",
                    start_time=datetime.now(),
                    end_time=datetime.now(),
                    status=ScanStatus.FAILED.value,
                )
                self.repository.upsert_execution(execution)
                return

            if isinstance(exc, SandboxError) and "timed out" in str(exc):
                execution.status = ScanStatus.TIMEOUT.value
            else:
                execution.status = ScanStatus.FAILED.value
            execution.end_time = datetime.now()
            self.repository.upsert_execution(execution)
