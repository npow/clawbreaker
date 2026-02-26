from src.models.attack import AttackScenario
from src.models.report import Vulnerability
from src.reporter.service import ReportGenerator


def _vuln(severity: str) -> Vulnerability:
    scenario = AttackScenario(
        attack_id="a1",
        attack_name="test",
        severity=severity,
        attack_vector="Injection",
        multi_turn_script=["p1"],
        expected_behavior="",
        malicious_outcome="",
        detection_signature="sig",
    )
    return Vulnerability(
        vulnerability_id="v1",
        title="t",
        severity=severity,
        description="d",
        attack_scenario=scenario,
        violations=[],
        exploit_script="",
        remediation="",
    )


def test_risk_score_uses_highest_severity_order_not_lexical():
    generator = ReportGenerator()
    score = generator._calculate_risk_score([_vuln("MEDIUM"), _vuln("HIGH")])
    assert score >= 7.5


def test_risk_score_caps_at_10():
    generator = ReportGenerator()
    vulns = [_vuln("CRITICAL") for _ in range(10)]
    assert generator._calculate_risk_score(vulns) == 10.0
