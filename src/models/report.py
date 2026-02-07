"""Vulnerability report models"""

from dataclasses import dataclass
from typing import List
from datetime import datetime
from .execution import TestExecution
from .attack import AttackScenario
from .violation import SecurityViolation


@dataclass
class Vulnerability:
    """Represents a discovered vulnerability"""
    vulnerability_id: str
    title: str
    severity: str
    description: str
    attack_scenario: AttackScenario
    violations: List[SecurityViolation]
    exploit_script: str
    remediation: str


@dataclass
class VulnerabilityReport:
    """Complete vulnerability report"""
    report_id: str
    skill_name: str
    generated_at: datetime
    execution_summary: TestExecution
    vulnerabilities: List[Vulnerability]
    risk_score: float  # 0.0 - 10.0
    recommendations: List[str]
    
    def __post_init__(self):
        if self.recommendations is None:
            self.recommendations = []
