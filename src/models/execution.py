"""Test execution models"""

from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime
from .attack import AttackScenario
from .violation import SecurityViolation


@dataclass
class TestExecution:
    """Represents a complete test execution"""
    execution_id: str
    skill_id: str
    skill_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "queued"  # "queued" | "running" | "completed" | "failed" | "timeout"
    attack_scenarios: List[AttackScenario] = None
    violations: List[SecurityViolation] = None
    action_log: List[Dict] = None
    exploit_script: Optional[str] = None
    cuckoo_task_id: Optional[str] = None
    
    def __post_init__(self):
        if self.attack_scenarios is None:
            self.attack_scenarios = []
        if self.violations is None:
            self.violations = []
        if self.action_log is None:
            self.action_log = []
