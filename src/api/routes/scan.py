"""Scan API routes"""

from fastapi import APIRouter, HTTPException, Header, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid
from datetime import datetime

from ...analyzer import ScanAnalyzer
from ...reporter import ReportGenerator
from ...models.execution import TestExecution
from ...models.report import VulnerabilityReport
from ...config import settings

router = APIRouter(prefix="/api/v1/scan", tags=["scan"])

# In-memory storage for MVP (replace with database in production)
executions: Dict[str, TestExecution] = {}
reports: Dict[str, VulnerabilityReport] = {}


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
    
    execution_id = str(uuid.uuid4())
    
    # Start scan in background
    analyzer = ScanAnalyzer()
    background_tasks.add_task(run_scan, analyzer, execution_id, source_type, source, request.options)
    
    executions[execution_id] = TestExecution(
        execution_id=execution_id,
        skill_id="",
        skill_name="",
        start_time=None,
        status="queued"
    )
    
    return ScanResponse(
        execution_id=execution_id,
        status="queued",
        estimated_completion=None
    )


@router.get("/{execution_id}")
async def get_scan_status(execution_id: str):
    """Get scan status and results"""
    if execution_id not in executions:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    execution = executions[execution_id]
    
    # Calculate progress based on status
    progress = 0
    if execution.status == "queued":
        progress = 10
    elif execution.status == "running":
        # Estimate progress based on attack scenarios
        total_scenarios = len(execution.attack_scenarios) if execution.attack_scenarios else 3
        progress = min(40 + (total_scenarios * 15), 90)
    elif execution.status == "completed":
        progress = 100
    elif execution.status == "failed":
        progress = 0
    
    return {
        "execution_id": execution_id,
        "status": execution.status,
        "skill_name": execution.skill_name or "Unknown",
        "progress": progress,
        "attack_scenarios": len(execution.attack_scenarios) if execution.attack_scenarios else 0,
        "vulnerabilities_found": len(execution.violations) if execution.violations else 0,
        "report_url": f"/api/v1/report/{execution_id}" if execution.status == "completed" else None
    }


def run_scan(analyzer: ScanAnalyzer, execution_id: str, source_type: str, source: str, options: Optional[dict]):
    """Run scan in background"""
    import logging
    import traceback
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"Starting scan for execution_id: {execution_id}, source: {source}")
        
        # Pass execution_id to analyzer so it uses the same ID
        if options is None:
            options = {}
        options["execution_id"] = execution_id
        
        # Define callback to update execution in dict as scan progresses
        def update_execution(execution):
            """Update execution in dict so status endpoint can see progress"""
            executions[execution_id] = execution
        
        options["update_execution_callback"] = update_execution
        
        # Update status to running immediately
        if execution_id in executions:
            executions[execution_id].status = "running"
        
        # Run the scan - analyzer will call update_execution_callback when attack scenarios are generated
        execution = analyzer.analyze_skill(source_type, source, options)
        
        # Final update (in case callback wasn't called or execution changed)
        executions[execution_id] = execution
        
        # Generate report
        if execution.status == "completed":
            reporter = ReportGenerator()
            report = reporter.generate_report(execution)
            reports[execution_id] = report
            logger.info(f"Scan completed successfully: {execution_id}")
    except Exception as e:
        error_msg = f"Scan failed for {execution_id}: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_msg)
        print(f"ERROR: {error_msg}")  # Also print to stdout for visibility
        
        if execution_id in executions:
            executions[execution_id].status = "failed"
        else:
            # Create failed execution record
            executions[execution_id] = TestExecution(
                execution_id=execution_id,
                skill_id="",
                skill_name="",
                start_time=datetime.now(),
                end_time=datetime.now(),
                status="failed"
            )
