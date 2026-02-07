"""Security violation models"""

from dataclasses import dataclass
from typing import Dict, Optional, Any
from datetime import datetime


@dataclass
class SecurityViolation:
    """Represents a security violation detected during skill execution"""
    violation_id: str
    timestamp: datetime
    source: str  # "falco" | "osquery" | "zeek" | "suricata" | "cuckoo"
    event_type: str  # Rule name or query name
    severity: str  # "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
    attack_scenario_id: Optional[str] = None
    details: str = ""
    raw_event: Dict[str, Any] = None
    container_id: Optional[str] = None
    process_info: Optional[Dict[str, Any]] = None
    network_info: Optional[Dict[str, Any]] = None
    file_info: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.raw_event is None:
            self.raw_event = {}
