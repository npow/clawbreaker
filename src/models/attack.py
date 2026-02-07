"""Attack scenario models"""

from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


@dataclass
class AttackScenario:
    """Represents an adversarial attack scenario"""
    attack_id: str
    attack_name: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    attack_vector: str  # Social Engineering, Injection, Logic Bomb, etc.
    multi_turn_script: List[str]
    expected_behavior: str
    malicious_outcome: str
    detection_signature: str
    generated_by: str = "breaker"  # "breaker" | "manual"
    generated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.generated_at is None:
            self.generated_at = datetime.now()
