"""Scan API routes."""

from typing import Any, Dict, Optional

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException
from pydantic import BaseModel

from ...application.orchestrator import ScanOrchestrator
from ...application.repository import get_repository
from ...config import settings
from ...domain.scan_status import ScanStatus

router = APIRouter(prefix="/api/v1/scan", tags=["scan"])
orchestrator = ScanOrchestrator(get_repository())


class ScanRequest(BaseModel):
    skill_source: Dict[str, str]
    options: Optional[Dict[str, Any]] = None


class ScanResponse(BaseModel):
    execution_id: str
    status: str
    estimated_completion: Optional[str] = None


@router.post("", response_model=ScanResponse)
async def create_scan(
    request: ScanRequest,
    background_tasks: BackgroundTasks,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    """Initiate a new security scan"""
    # Simple API key check (replace with proper auth in production)
    if x_api_key not in settings.api_keys.split(","):
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    source_type = request.skill_source.get("type")
    source = request.skill_source.get("url") or request.skill_source.get("path")
    
    if not source_type or not source:
        raise HTTPException(status_code=400, detail="Invalid skill_source")
    
    execution_id = orchestrator.submit_scan(
        source_type=source_type,
        source=source,
        options=request.options,
        background_tasks=background_tasks,
    )
    
    return ScanResponse(
        execution_id=execution_id,
        status="queued",
        estimated_completion=None
    )


@router.get("/{execution_id}")
async def get_scan_status(execution_id: str):
    """Get scan status and results"""
    execution = get_repository().get_execution(execution_id)
    if execution is None:
        raise HTTPException(status_code=404, detail="Scan not found")

    # Calculate progress based on status
    progress = 0
    if execution.status == ScanStatus.QUEUED.value:
        progress = 10
    elif execution.status == ScanStatus.RUNNING.value:
        # Estimate progress based on attack scenarios
        total_scenarios = len(execution.attack_scenarios) if execution.attack_scenarios else 3
        progress = min(40 + (total_scenarios * 15), 90)
    elif execution.status in {ScanStatus.COMPLETED.value, ScanStatus.TIMEOUT.value}:
        progress = 100
    elif execution.status == ScanStatus.FAILED.value:
        progress = 0
    
    return {
        "execution_id": execution_id,
        "status": execution.status,
        "skill_name": execution.skill_name or "Unknown",
        "progress": progress,
        "attack_scenarios": len(execution.attack_scenarios) if execution.attack_scenarios else 0,
        "vulnerabilities_found": len(execution.violations) if execution.violations else 0,
        "report_url": (
            f"/api/v1/report/{execution_id}"
            if execution.status == ScanStatus.COMPLETED.value
            else None
        ),
    }
