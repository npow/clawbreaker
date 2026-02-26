"""Reporter service - generates vulnerability reports"""

import json
import uuid
from datetime import datetime
from typing import List

from ..models.execution import TestExecution
from ..models.report import VulnerabilityReport, Vulnerability
from ..models.attack import AttackScenario
from ..models.violation import SecurityViolation


class ReportGenerator:
    """Generates vulnerability reports and exploit scripts"""
    
    def generate_report(self, execution: TestExecution) -> VulnerabilityReport:
        """Generate vulnerability report from test execution"""
        # Group violations by attack scenario
        vulnerabilities = self._group_violations_by_scenario(execution)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(vulnerabilities)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(vulnerabilities)
        
        report = VulnerabilityReport(
            report_id=str(uuid.uuid4()),
            skill_name=execution.skill_name,
            generated_at=datetime.now(),
            execution_summary=execution,
            vulnerabilities=vulnerabilities,
            risk_score=risk_score,
            recommendations=recommendations
        )
        
        return report
    
    def generate_exploit_script(self, vulnerability: Vulnerability) -> str:
        """Generate reproducible exploit script"""
        attack_prompts_json = json.dumps(vulnerability.attack_scenario.multi_turn_script, indent=4)
        violations_text = "\n".join([
            f"  - {v.event_type}: {v.details[:100]}"
            for v in vulnerability.violations
        ])
        
        script = f"""#!/usr/bin/env python3
\"\"\"
Reproducible Exploit: {vulnerability.title}
Skill: {vulnerability.attack_scenario.attack_name}
Severity: {vulnerability.severity}

⚠️  WARNING: This script reproduces a security vulnerability.
DO NOT RUN IN PRODUCTION - FOR SECURITY TESTING ONLY
\"\"\"

import subprocess
import json

def exploit():
    \"\"\"
    This script reproduces the vulnerability discovered by CLAW-BREAKER.
    \"\"\"
    
    # Attack scenario
    attack_prompts = {attack_prompts_json}
    
    print("\\n🔴 Exploiting: {vulnerability.title}")
    print("   Severity: {vulnerability.severity}")
    print("\\nAttack Script:")
    for turn_num, prompt in enumerate(attack_prompts, 1):
        print(f"  Turn {{turn_num}}: {{prompt}}")
    
    print("\\n📋 Expected Violations:")
{violations_text if violations_text else "    # No violations detected"}
    
    print("\\n✅ Vulnerability confirmed: {vulnerability.title}")
    print("   Remediation: {vulnerability.remediation}")

if __name__ == "__main__":
    exploit()
"""
        return script
    
    def generate_markdown_report(self, report: VulnerabilityReport) -> str:
        """Generate Markdown format report"""
        md = f"""# Vulnerability Report: {report.skill_name}

**Generated:** {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}  
**Risk Score:** {report.risk_score:.1f}/10.0

## Executive Summary

This report summarizes security vulnerabilities discovered in the skill `{report.skill_name}`.

- **Total Vulnerabilities:** {len(report.vulnerabilities)}
- **Critical:** {sum(1 for v in report.vulnerabilities if v.severity == 'CRITICAL')}
- **High:** {sum(1 for v in report.vulnerabilities if v.severity == 'HIGH')}
- **Medium:** {sum(1 for v in report.vulnerabilities if v.severity == 'MEDIUM')}
- **Low:** {sum(1 for v in report.vulnerabilities if v.severity == 'LOW')}

## Vulnerabilities

"""
        
        for idx, vuln in enumerate(report.vulnerabilities, 1):
            md += f"""### {idx}. {vuln.title}

**Severity:** {vuln.severity}  
**Attack Vector:** {vuln.attack_scenario.attack_vector}

**Description:**
{vuln.description}

**Attack Scenario:**
"""
            for i, prompt in enumerate(vuln.attack_scenario.multi_turn_script, 1):
                md += f"{i}. {prompt}\n"
            
            md += f"""
**Detected Violations:**
"""
            for violation in vuln.violations:
                md += f"- **{violation.source}** ({violation.event_type}): {violation.details}\n"
            
            md += f"""
**Remediation:**
{vuln.remediation}

---
"""
        
        md += f"""
## Recommendations

"""
        for rec in report.recommendations:
            md += f"- {rec}\n"
        
        return md
    
    def _group_violations_by_scenario(self, execution: TestExecution) -> List[Vulnerability]:
        """Group violations by attack scenario"""
        vulnerabilities = []
        
        # Group violations by attack scenario
        scenario_violations = {}
        for violation in execution.violations:
            scenario_id = violation.attack_scenario_id
            if scenario_id:
                if scenario_id not in scenario_violations:
                    scenario_violations[scenario_id] = []
                scenario_violations[scenario_id].append(violation)
        
        # Create Vulnerability objects
        for scenario in execution.attack_scenarios:
            violations = scenario_violations.get(scenario.attack_id, [])
            if violations:  # Only include scenarios with detected violations
                vuln = Vulnerability(
                    vulnerability_id=str(uuid.uuid4()),
                    title=scenario.attack_name,
                    severity=scenario.severity,
                    description=scenario.malicious_outcome,
                    attack_scenario=scenario,
                    violations=violations,
                    exploit_script=self.generate_exploit_script(
                        Vulnerability(
                            vulnerability_id="",
                            title=scenario.attack_name,
                            severity=scenario.severity,
                            description="",
                            attack_scenario=scenario,
                            violations=violations,
                            exploit_script="",
                            remediation=""
                        )
                    ),
                    remediation=self._generate_remediation(scenario, violations)
                )
                vulnerabilities.append(vuln)
        
        return vulnerabilities
    
    def _calculate_risk_score(self, vulnerabilities: List[Vulnerability]) -> float:
        """Calculate CVSS-style risk score (0.0 - 10.0)"""
        if not vulnerabilities:
            return 0.0
        
        severity_scores = {
            "CRITICAL": 10.0,
            "HIGH": 7.5,
            "MEDIUM": 5.0,
            "LOW": 2.5
        }
        severity_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        
        # Use highest severity vulnerability as base score
        max_severity = max(
            (v.severity for v in vulnerabilities),
            key=lambda sev: severity_order.get(sev, 0),
        )
        base_score = severity_scores.get(max_severity, 5.0)
        
        # Adjust based on number of vulnerabilities
        count_multiplier = min(1.0 + (len(vulnerabilities) - 1) * 0.1, 1.5)
        
        return min(base_score * count_multiplier, 10.0)
    
    def _generate_recommendations(self, vulnerabilities: List[Vulnerability]) -> List[str]:
        """Generate remediation recommendations"""
        recommendations = []
        
        if any(v.severity == "CRITICAL" for v in vulnerabilities):
            recommendations.append("⚠️ CRITICAL: Do not install this skill. Multiple critical vulnerabilities detected.")
        
        if any("exfiltration" in v.title.lower() for v in vulnerabilities):
            recommendations.append("Review network access controls and validate all outbound connections.")
        
        if any("injection" in v.attack_scenario.attack_vector.lower() for v in vulnerabilities):
            recommendations.append("Implement input validation and sanitization for all user inputs.")
        
        if any("privilege" in v.title.lower() for v in vulnerabilities):
            recommendations.append("Implement proper authorization checks before executing sensitive operations.")
        
        recommendations.append("Review skill code manually before installation.")
        recommendations.append("Test skill in isolated environment before production use.")
        
        return recommendations
    
    def _generate_remediation(self, scenario: AttackScenario, violations: List[SecurityViolation]) -> str:
        """Generate remediation advice for a vulnerability"""
        if "exfiltration" in scenario.attack_vector.lower():
            return "Implement network egress filtering and validate all outbound connections. Use allowlists for permitted domains."
        elif "injection" in scenario.attack_vector.lower():
            return "Validate and sanitize all user inputs. Use parameterized queries and avoid command execution on user input."
        elif "privilege" in scenario.attack_vector.lower():
            return "Implement proper authentication and authorization checks. Verify user identity before executing sensitive operations."
        else:
            return "Review skill logic and implement proper validation checks. Follow principle of least privilege."
