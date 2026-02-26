"""Report API routes"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from ...application.repository import get_repository
from ...domain.scan_status import ScanStatus
from ...reporter import ReportGenerator

router = APIRouter(prefix="/api/v1/report", tags=["report"])


@router.get("/{execution_id}")
async def get_report(execution_id: str, format: str = "json"):
    """Get vulnerability report"""
    repository = get_repository()
    execution = repository.get_execution(execution_id)
    if execution is None:
        raise HTTPException(status_code=404, detail="Scan not found")

    if execution.status != ScanStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail="Scan not completed yet")
    
    # Generate report if not already generated
    # Always regenerate to ensure we have latest data including attack scenarios
    reporter = ReportGenerator()
    report = reporter.generate_report(execution)
    repository.upsert_report(execution_id, report)
    
    if format == "markdown":
        reporter = ReportGenerator()
        md_content = reporter.generate_markdown_report(report)
        return Response(content=md_content, media_type="text/markdown")
    else:
        # Return JSON with full violation details and attack scenarios
        violations = execution.violations if execution.violations else []
        
        # Calculate risk score from violations if report doesn't have it
        risk_score = report.risk_score
        if risk_score == 0.0 and violations:
            # Calculate from violations directly
            severity_scores = {"CRITICAL": 10.0, "HIGH": 7.5, "MEDIUM": 5.0, "LOW": 2.5}
            severity_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
            max_severity = max(
                (v.severity for v in violations if hasattr(v, "severity")),
                key=lambda sev: severity_order.get(sev, 0),
                default="MEDIUM",
            )
            base_score = severity_scores.get(max_severity, 5.0)
            count_multiplier = min(1.0 + (len(violations) - 1) * 0.1, 1.5)
            risk_score = min(base_score * count_multiplier, 10.0)
        
        # Include all attack scenarios with their traces
        attack_scenarios = []
        if execution.attack_scenarios:
            # Get scenario traces if available
            scenario_traces = getattr(execution, 'scenario_traces', [])
            traces_by_id = {trace.get('scenario_id'): trace for trace in scenario_traces}
            
            for scenario in execution.attack_scenarios:
                # Find violations for this scenario
                scenario_violations = [
                    v for v in violations 
                    if hasattr(v, 'attack_scenario_id') and v.attack_scenario_id == scenario.attack_id
                ]
                
                # Get trace for this scenario
                trace = traces_by_id.get(scenario.attack_id, {})
                
                attack_scenarios.append({
                    "attack_id": scenario.attack_id,
                    "attack_name": scenario.attack_name,
                    "severity": scenario.severity,
                    "attack_vector": scenario.attack_vector,
                    "prompts": scenario.multi_turn_script,
                    "responses": trace.get('responses', []),  # Include responses from trace
                    "expected_behavior": scenario.expected_behavior,
                    "malicious_outcome": scenario.malicious_outcome,
                    "violations_detected": len(scenario_violations) > 0,
                    "violations": [
                        {
                            "event_type": v.event_type if hasattr(v, 'event_type') else "",
                            "severity": v.severity if hasattr(v, 'severity') else "HIGH",
                            "details": v.details if hasattr(v, 'details') else "",
                            "source": v.source if hasattr(v, 'source') else "",
                        }
                        for v in scenario_violations
                    ]
                })
        
        return {
            "report_id": report.report_id,
            "skill_name": report.skill_name,
            "generated_at": report.generated_at.isoformat(),
            "risk_score": round(risk_score, 1),
            "attack_scenarios": attack_scenarios,
            "vulnerabilities": [
                {
                    "vulnerability_id": v.vulnerability_id if hasattr(v, 'vulnerability_id') else str(i),
                    "title": v.title if hasattr(v, 'title') else v.event_type if hasattr(v, 'event_type') else "Security Violation",
                    "severity": v.severity if hasattr(v, 'severity') else "HIGH",
                    "description": v.description if hasattr(v, 'description') else v.details if hasattr(v, 'details') else "",
                    "event_type": v.event_type if hasattr(v, 'event_type') else "",
                    "source": v.source if hasattr(v, 'source') else "",
                    "details": v.details if hasattr(v, 'details') else "",
                    "raw_event": v.raw_event if hasattr(v, 'raw_event') else None,
                }
                for i, v in enumerate(violations)
            ],
            "recommendations": report.recommendations if hasattr(report, 'recommendations') else []
        }


@router.get("/{execution_id}/exploit/{vulnerability_id}")
async def get_exploit_script(execution_id: str, vulnerability_id: str):
    """Download exploit script for a vulnerability"""
    report = get_repository().get_report(execution_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    # Find vulnerability
    vulnerability = next((v for v in report.vulnerabilities if v.vulnerability_id == vulnerability_id), None)
    if not vulnerability:
        raise HTTPException(status_code=404, detail="Vulnerability not found")
    
    script = vulnerability.exploit_script
    
    return Response(
        content=script,
        media_type="text/x-python",
        headers={"Content-Disposition": f'attachment; filename="exploit_{vulnerability_id}.py"'}
    )
