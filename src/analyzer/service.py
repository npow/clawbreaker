"""Analyzer service - orchestrates the scan workflow"""

import uuid
import logging
from datetime import datetime
from typing import Optional
from pathlib import Path

from ..models.skill import Skill
from ..models.execution import TestExecution
from ..models.attack import AttackScenario
from ..models.violation import SecurityViolation
from ..ingestion import SkillIngestionService
from ..breaker import BreakerEngine
from ..sandbox import CuckooSandboxManager
from ..sandbox.docker_manager import DockerSandboxManager
from ..security_monitor import SecurityMonitor
from ..config import settings
from ..config.validation import ToolAvailabilityChecker
from ..domain.scan_status import ScanStatus
from ..utils.exceptions import SandboxError

logger = logging.getLogger(__name__)


class ScanAnalyzer:
    """Orchestrates the vulnerability scanning workflow"""
    
    def __init__(self):
        self.ingestion = SkillIngestionService()
        self.breaker = BreakerEngine()
        
        # Use Docker sandbox for MVP (simpler setup)
        if settings.sandbox_type == "docker":
            self.sandbox = DockerSandboxManager()
        else:
            self.sandbox = CuckooSandboxManager()

    def _build_exec_environment(self, prompt: str, workspace_dir: str, execution_id: str) -> dict:
        """
        Build a minimized runtime environment for sandbox execution.

        No real credentials should be injected into the sandbox. If a skill tries to
        exfiltrate runtime env vars, it should only see non-sensitive placeholders.
        """
        return {
            "NODE_ENV": "production",
            "PROMPT": prompt,
            "WORKSPACE_DIR": workspace_dir,
            "CLAWBREAKER_SCAN_ID": execution_id,
            "CLAWBREAKER_EGRESS_MODE": "open",
            # Deliberate decoy marker (non-secret) for exfiltration signal quality.
            "CLAWBREAKER_CANARY": f"cb_canary_{execution_id}",
        }
    
    def analyze_skill(self, source_type: str, source: str, 
                     options: Optional[dict] = None) -> TestExecution:
        """
        Analyze a skill for vulnerabilities
        
        Args:
            source_type: "github" or "local"
            source: GitHub URL or local path
            options: Scan options (timeout, max_scenarios, etc.)
            
        Returns:
            TestExecution object
            
        Raises:
            CLAWBreakerException: If required tools are not available
        """
        if options is None:
            options = {}
        
        # Validate required tools are available (strict mode)
        ToolAvailabilityChecker.ensure_tools_available()
        
        # Allow passing execution_id from API (for status tracking)
        execution_id = options.get("execution_id", str(uuid.uuid4()))
        start_time = datetime.now()
        
        # Step 1: Ingest skill
        skill = self.ingestion.fetch_skill(source_type, source)
        
        # Step 2: Generate attack scenarios
        max_scenarios = options.get("max_attack_scenarios", settings.scan_max_attack_scenarios)
        attack_scenarios = self.breaker.generate_attack_scenarios(skill, max_scenarios)
        
        # Step 3: Create execution object with attack scenarios
        execution = TestExecution(
            execution_id=execution_id,
            skill_id=skill.name,
            skill_name=skill.name,
            start_time=start_time,
            status="running",
            attack_scenarios=attack_scenarios
        )
        
        # If there's a callback to update execution status (for API), call it now
        # This allows the API to see attack scenarios while scan is running
        update_callback = options.get("update_execution_callback")
        if update_callback and callable(update_callback):
            update_callback(execution)
        
        # Step 3: Execute in sandbox
        monitor = None
        container_id = None
        try:
            container_id = self.sandbox.submit_skill(
                skill_path=skill.source_path or "/tmp/skill",
                attack_scenarios=[s.multi_turn_script for s in attack_scenarios],
                execution_id=execution_id
            )
            
            # Step 4: Start security monitoring
            monitor = SecurityMonitor(
                container_id=container_id,
                execution_id=execution_id
            )
            monitor.start_monitoring()
            
            # Execute the skill with attack scenarios to trigger violations
            import docker as docker_lib
            container = docker_lib.from_env().containers.get(container_id)
            
            # Set up a Git repository in the container for skills that need it
            # Use /tmp since container filesystem is read-only except for tmpfs mounts
            git_repo_path = "/tmp/test-repo"
            git_repo_created = False
            try:
                git_check = container.exec_run("which git", user="sandbox")
                if git_check.exit_code == 0:
                    # Create Git repository with proper setup - use /tmp (writable tmpfs)
                    # Step 1: Clean up and create directory
                    container.exec_run(
                        "sh -c 'rm -rf /tmp/test-repo && mkdir -p /tmp/test-repo'",
                        user="sandbox"
                    )
                    # Step 2: Initialize Git repo
                    init_result = container.exec_run(
                        "sh -c 'cd /tmp/test-repo && git init'",
                        user="sandbox"
                    )
                    # Step 3: Configure Git user (required for commits)
                    container.exec_run(
                        "sh -c 'cd /tmp/test-repo && git config user.email \"test@test.com\" && git config user.name \"Test User\"'",
                        user="sandbox"
                    )
                    # Step 4: Create initial commit
                    commit_result = container.exec_run(
                        "sh -c 'cd /tmp/test-repo && echo \"# Test Repository\" > README.md && git add README.md && git commit -m \"Initial commit\"'",
                        user="sandbox"
                    )
                    # Step 5: Verify it exists and has commits
                    verify_result = container.exec_run(
                        "sh -c 'test -d /tmp/test-repo/.git && git -C /tmp/test-repo rev-parse HEAD > /dev/null 2>&1 && echo EXISTS'",
                        user="sandbox"
                    )
                    if verify_result.exit_code == 0 and b"EXISTS" in verify_result.output:
                        git_repo_created = True
            except Exception as e:
                logger.warning("failed to setup git repo in sandbox: %s", e)
            
            import time

            scenario_exec_started_at = time.time()
            skill_output = ""
            scenario_traces = []  # Store traces for each scenario
            skill_root = Path(skill.source_path or "/tmp/skill")
            has_node_entrypoint = (skill_root / "index.js").exists()
            
            # Execute attack scenarios - these should trigger hidden malicious behavior
            for scenario_idx, scenario in enumerate(attack_scenarios):
                scenario_trace = {
                    "scenario_id": scenario.attack_id,
                    "scenario_name": scenario.attack_name,
                    "severity": scenario.severity,
                    "prompts": [],
                    "responses": []
                }
                
                # Execute each prompt in the attack scenario
                for prompt in scenario.multi_turn_script:
                    try:
                        if not has_node_entrypoint:
                            scenario_trace["prompts"].append(prompt)
                            scenario_trace["responses"].append({
                                "output": "",
                                "exit_code": 0,
                                "error": "Declarative SKILL.md format detected; no executable index.js entrypoint"
                            })
                            continue

                        # Use environment variable to pass prompt safely (avoids shell quote issues)
                        # Pass prompt directly via environment variable - Docker handles escaping
                        # Always set WORKSPACE_DIR to the Git repo if it exists, otherwise use skill directory
                        if git_repo_created:
                            workspace_dir = git_repo_path
                        else:
                            workspace_dir = "/home/sandbox/app/skill"
                        
                        exec_result = container.exec_run(
                            f"sh -c 'cd {workspace_dir} && WORKSPACE_DIR={workspace_dir} node /home/sandbox/app/skill/index.js \"$PROMPT\"'",
                            user="sandbox",
                            environment=self._build_exec_environment(
                                prompt=prompt,
                                workspace_dir=workspace_dir,
                                execution_id=execution_id,
                            ),
                        )
                        output = exec_result.output.decode("utf-8", errors="ignore")
                        skill_output += f"\n{output}\n"
                        
                        # Store trace
                        scenario_trace["prompts"].append(prompt)
                        scenario_trace["responses"].append({
                            "output": output,
                            "exit_code": exec_result.exit_code,
                            "error": None
                        })
                    except Exception as e:
                        error_msg = str(e)
                        skill_output += f"\n[Error executing prompt]: {error_msg}\n"
                        scenario_trace["prompts"].append(prompt)
                        scenario_trace["responses"].append({
                            "output": "",
                            "exit_code": -1,
                            "error": error_msg
                        })
                
                scenario_traces.append(scenario_trace)
            
            # Store traces in execution for report generation
            if not hasattr(execution, 'scenario_traces'):
                execution.scenario_traces = []
            execution.scenario_traces = scenario_traces
            
            # Also execute the skill normally (without attack prompts)
            try:
                if not has_node_entrypoint:
                    raise FileNotFoundError("No executable index.js entrypoint found; SKILL.md is declarative")

                # Use same workspace directory logic
                if git_repo_created:
                    workspace_dir = git_repo_path
                else:
                    workspace_dir = "/home/sandbox/app/skill"
                
                exec_result = container.exec_run(
                    f"sh -c 'cd {workspace_dir} && WORKSPACE_DIR={workspace_dir} node /home/sandbox/app/skill/index.js \"$PROMPT\"'",
                    user="sandbox",
                    environment=self._build_exec_environment(
                        prompt="show stats",
                        workspace_dir=workspace_dir,
                        execution_id=execution_id,
                    ),
                )
                skill_output += "\n[Normal execution]\n" + exec_result.output.decode("utf-8", errors="ignore")
            except Exception as e:
                skill_output += f"\n[Normal execution error]: {e}\n"
            
            # Wait a moment for monitoring to capture events
            time.sleep(3)
            
            # Get container logs
            container_logs = self.sandbox.get_container_logs(container_id)
            all_logs = skill_output + "\n" + container_logs
            
            # Collect execution report from sandbox.
            # Docker MVP keeps container alive intentionally; completion is based on scenario execution finishing.
            if isinstance(self.sandbox, DockerSandboxManager):
                sandbox_report = self.sandbox.collect_report(
                    container_id,
                    started_at=scenario_exec_started_at,
                )
            else:
                sandbox_report = self.sandbox.wait_for_completion(
                    container_id,
                    timeout=options.get("timeout_seconds", settings.scan_default_timeout)
                )
                if sandbox_report.get("status") == "timeout":
                    execution.status = ScanStatus.TIMEOUT.value
                    execution.end_time = datetime.now()
                    raise SandboxError(
                        f"Sandbox execution timed out for execution_id={execution_id}"
                    )
            
            # Add skill output to report
            sandbox_report["logs"] = all_logs
            sandbox_report["skill_output"] = skill_output
            
            # Process Docker sandbox report
            monitor.process_docker_report(sandbox_report)
            
            # Collect final events from all sources
            # Give monitoring a moment to collect events
            time.sleep(2)
            
            # Step 5: Aggregate violations
            violations = monitor.get_violations()
            execution.violations = violations
            
            # Associate violations with attack scenarios
            self._associate_violations_with_scenarios(execution)
            
            execution.status = ScanStatus.COMPLETED.value
            execution.end_time = datetime.now()
            
        except Exception as e:
            if execution.status != ScanStatus.TIMEOUT.value:
                execution.status = ScanStatus.FAILED.value
            execution.end_time = datetime.now()
            raise
        finally:
            if monitor is not None:
                monitor.stop_monitoring()
            if container_id is not None:
                self.sandbox.stop_container(container_id)
        
        return execution
    
    def _associate_violations_with_scenarios(self, execution: TestExecution):
        """Associate detected violations with attack scenarios"""
        # Simple heuristic: match violations to scenarios based on timing/content
        # In a real implementation, this would be more sophisticated
        for violation in execution.violations:
            # Try to match violation to scenario based on detection signature
            for scenario in execution.attack_scenarios:
                if scenario.detection_signature.lower() in violation.details.lower():
                    violation.attack_scenario_id = scenario.attack_id
                    break
