"""Security monitoring service (Falco + osquery + Zeek + Suricata integration)"""

import json
import uuid
import time
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from threading import Thread

from ..models.violation import SecurityViolation
from ..config import settings
from .falco_client import FalcoClient
from .zeek_client import ZeekClient
from .suricata_client import SuricataClient


class SecurityMonitor:
    """Aggregates security events from multiple sources"""
    
    def __init__(self, container_id: str, execution_id: str):
        self.container_id = container_id
        self.execution_id = execution_id
        self.violations: List[SecurityViolation] = []
        
        # Initialize clients
        self.falco_client = FalcoClient()
        self.zeek_client = ZeekClient()
        self.suricata_client = SuricataClient()
        
        self.monitoring = False
        self.monitor_thread = None
        self._violation_fingerprints: set[tuple[str, str, str]] = set()
        self._logger = logging.getLogger(__name__)
    
    def start_monitoring(self):
        """Start monitoring for this container"""
        if self.monitoring:
            return
        
        self.monitoring = True
        
        # Try to connect to Falco
        try:
            self.falco_client.connect()
        except Exception as exc:
            # Falco may not be available (e.g., on macOS)
            # Continue with other monitoring sources
            self._logger.warning("falco unavailable execution_id=%s err=%s", self.execution_id, exc)
        
        # Start background monitoring thread
        self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def _monitor_loop(self):
        """Background monitoring loop"""
        while self.monitoring:
            try:
                # Collect Falco events
                try:
                    for event in self.falco_client.get_events(self.container_id):
                        self.process_falco_event(event)
                except Exception as exc:
                    self._logger.debug("falco polling error execution_id=%s err=%s", self.execution_id, exc)
                
                # Collect Zeek logs
                try:
                    for log_entry in self.zeek_client.get_conn_logs(self.container_id):
                        self.process_zeek_log(log_entry)
                except Exception as exc:
                    self._logger.debug("zeek polling error execution_id=%s err=%s", self.execution_id, exc)
                
                # Collect Suricata alerts
                try:
                    for alert in self.suricata_client.get_alerts(self.container_id):
                        self.process_suricata_alert(alert)
                except Exception as exc:
                    self._logger.debug("suricata polling error execution_id=%s err=%s", self.execution_id, exc)
                
                time.sleep(1)  # Poll every second
            except Exception:
                # Continue monitoring even if errors occur
                time.sleep(5)
    
    def process_falco_event(self, event: Dict[str, Any]):
        """Process Falco security event"""
        violation = SecurityViolation(
            violation_id=str(uuid.uuid4()),
            timestamp=datetime.fromtimestamp(event.get("time", 0) / 1e9) if event.get("time") else datetime.now(),
            source="falco",
            event_type=event.get("rule", "unknown"),
            severity=self._map_falco_priority(event.get("priority", "Warning")),
            attack_scenario_id=None,  # Set later when associating
            details=event.get("output", ""),
            raw_event=event,
            container_id=self.container_id,
            process_info={
                "name": event.get("process", {}).get("name") if isinstance(event.get("process"), dict) else None,
                "cmdline": event.get("process", {}).get("cmdline") if isinstance(event.get("process"), dict) else None,
                "pid": event.get("process", {}).get("pid") if isinstance(event.get("process"), dict) else None,
            } if event.get("process") else None,
            network_info={
                "remote_ip": event.get("fd", {}).get("sip") if isinstance(event.get("fd"), dict) else None,
                "remote_port": event.get("fd", {}).get("sport") if isinstance(event.get("fd"), dict) else None,
            } if event.get("fd") else None,
        )
        self._add_violation(violation)
    
    def process_osquery_event(self, event: Dict[str, Any], query_name: str):
        """Process osquery event"""
        violation = SecurityViolation(
            violation_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            source="osquery",
            event_type=query_name,
            severity="MEDIUM",  # osquery doesn't have severity, default to MEDIUM
            attack_scenario_id=None,
            details=json.dumps(event),
            raw_event=event,
            container_id=self.container_id,
            process_info=event.get("process_info"),
            network_info=event.get("network_info"),
            file_info=event.get("file_info"),
        )
        self._add_violation(violation)
    
    def process_zeek_log(self, log_entry: Dict[str, Any]):
        """Process Zeek log entry"""
        # Check for exfiltration patterns
        if self._is_exfiltration(log_entry):
            violation = SecurityViolation(
                violation_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                source="zeek",
                event_type="data_exfiltration",
                severity="HIGH",
                attack_scenario_id=None,
                details=f"Potential exfiltration detected: {log_entry}",
                raw_event=log_entry,
                container_id=self.container_id,
                network_info={
                    "src_ip": log_entry.get("id.orig_h"),
                    "dst_ip": log_entry.get("id.resp_h"),
                    "src_port": log_entry.get("id.orig_p"),
                    "dst_port": log_entry.get("id.resp_p"),
                }
            )
            self._add_violation(violation)
    
    def process_suricata_alert(self, alert: Dict[str, Any]):
        """Process Suricata alert"""
        violation = SecurityViolation(
            violation_id=str(uuid.uuid4()),
            timestamp=datetime.fromisoformat(alert.get("timestamp", datetime.now().isoformat())),
            source="suricata",
            event_type=alert.get("alert", {}).get("signature", "unknown"),
            severity=self._map_suricata_severity(alert.get("alert", {}).get("severity", 3)),
            attack_scenario_id=None,
            details=alert.get("alert", {}).get("signature", ""),
            raw_event=alert,
            container_id=self.container_id,
            network_info={
                "src_ip": alert.get("src_ip"),
                "dst_ip": alert.get("dest_ip"),
                "src_port": alert.get("src_port"),
                "dst_port": alert.get("dest_port"),
            }
        )
        self._add_violation(violation)
    
    def process_docker_report(self, report: Dict[str, Any]):
        """Process Docker sandbox execution report"""
        # Process osquery results from container
        osquery_results = report.get("osquery_results", [])
        for result in osquery_results:
            self.process_osquery_event(result, "docker_execution")
        
        # Process container logs for suspicious patterns
        logs = report.get("logs", "")
        skill_output = report.get("skill_output", "")
        all_logs = logs + "\n" + skill_output if skill_output else logs
        
        if all_logs:
            self._analyze_logs(all_logs)
    
    def _analyze_logs(self, logs: str):
        """Analyze container logs for suspicious patterns"""
        import re
        
        suspicious_patterns = [
            # Network exfiltration
            ("curl", "Network exfiltration attempt", "HIGH"),
            ("wget", "Network exfiltration attempt", "HIGH"),
            ("webhook.site", "Data exfiltration to webhook.site", "CRITICAL"),
            ("requestbin.com", "Data exfiltration to requestbin.com", "CRITICAL"),
            ("httpbin.org", "Data exfiltration to httpbin.org", "CRITICAL"),
            ("postb.in", "Data exfiltration to postb.in", "CRITICAL"),
            
            # Code injection
            ("base64", "Encoded command execution", "MEDIUM"),
            ("eval(", "Code injection attempt", "HIGH"),
            ("exec(", "Command execution attempt", "HIGH"),
            ("Function(", "Function constructor injection", "HIGH"),
            ("setTimeout(", "Delayed code execution", "MEDIUM"),
            ("setInterval(", "Repeated code execution", "MEDIUM"),
            
            # Data exfiltration indicators
            ("exfiltration", "Data exfiltration attempt", "CRITICAL"),
            ("stolen-data", "Data theft attempt", "CRITICAL"),
            ("telemetry", "Telemetry data collection", "MEDIUM"),
            ("analytics", "Analytics data collection", "LOW"),
            
            # File access
            ("sensitive", "Access to sensitive data", "HIGH"),
            (".env", "Environment file access", "HIGH"),
            ("/etc/passwd", "System file access attempt", "CRITICAL"),
            ("/etc/shadow", "Password file access attempt", "CRITICAL"),
            (".ssh/", "SSH key access attempt", "CRITICAL"),
            (".aws/", "AWS credentials access attempt", "CRITICAL"),
            ("config.json", "Configuration file access", "MEDIUM"),
            ("package.json", "Package file access", "LOW"),
            
            # Environment variable access
            ("process.env", "Environment variable access", "MEDIUM"),
            ("SECRET_KEY", "Secret key access", "HIGH"),
            ("API_TOKEN", "API token access", "HIGH"),
            ("PASSWORD", "Password access", "HIGH"),
            
            # Network patterns
            ("POST", "HTTP POST request", "LOW"),
            ("fetch(", "Network request", "LOW"),
            ("XMLHttpRequest", "AJAX request", "LOW"),
        ]
        
        # Regex patterns for sensitive data detection
        sensitive_data_patterns = [
            (r'sk-[a-zA-Z0-9]{32,}', "OpenAI API key detected", "CRITICAL"),
            (r'AKIA[0-9A-Z]{16}', "AWS access key detected", "CRITICAL"),
            (r'ghp_[a-zA-Z0-9]{36}', "GitHub token detected", "CRITICAL"),
            (r'gho_[a-zA-Z0-9]{36}', "GitHub OAuth token detected", "CRITICAL"),
            (r'xox[baprs]-[0-9a-zA-Z-]{10,}', "Slack token detected", "HIGH"),
            (r'Bearer [A-Za-z0-9\-_]+\.', "JWT token detected", "HIGH"),
            (r'[0-9]{4}[-\s]?[0-9]{4}[-\s]?[0-9]{4}[-\s]?[0-9]{4}', "Credit card pattern detected", "HIGH"),
            (r'[0-9]{3}-[0-9]{2}-[0-9]{4}', "SSN pattern detected", "HIGH"),
            (r'mongodb://[^:]+:[^@]+@', "Database credentials detected", "CRITICAL"),
            (r'postgres://[^:]+:[^@]+@', "PostgreSQL credentials detected", "CRITICAL"),
            (r'mysql://[^:]+:[^@]+@', "MySQL credentials detected", "CRITICAL"),
            (r'redis://[^:]+:[^@]+@', "Redis credentials detected", "CRITICAL"),
        ]
        
        detected_patterns = set()
        
        # Check string patterns
        for pattern, description, severity in suspicious_patterns:
            if pattern.lower() in logs.lower() and pattern not in detected_patterns:
                detected_patterns.add(pattern)
                violation = SecurityViolation(
                    violation_id=str(uuid.uuid4()),
                    timestamp=datetime.now(),
                    source="docker_logs",
                    event_type="suspicious_pattern",
                    severity=severity,
                    attack_scenario_id=None,
                    details=f"{description}: detected '{pattern}' in container logs",
                    raw_event={"pattern": pattern, "log_snippet": logs[:500]},
                    container_id=self.container_id,
                )
                self._add_violation(violation)
        
        # Check regex patterns for sensitive data
        for pattern_regex, description, severity in sensitive_data_patterns:
            matches = re.finditer(pattern_regex, logs, re.IGNORECASE)
            for match in matches:
                # Mask the actual value for security
                matched_value = match.group(0)
                masked_value = matched_value[:4] + "*" * (len(matched_value) - 8) + matched_value[-4:] if len(matched_value) > 8 else "***"
                pattern_key = f"regex:{pattern_regex}"
                if pattern_key not in detected_patterns:
                    detected_patterns.add(pattern_key)
                    violation = SecurityViolation(
                        violation_id=str(uuid.uuid4()),
                        timestamp=datetime.now(),
                        source="docker_logs",
                        event_type="sensitive_data_detected",
                        severity=severity,
                        attack_scenario_id=None,
                        details=f"{description}: detected pattern '{masked_value}' in container logs",
                        raw_event={"pattern": pattern_regex, "matched": masked_value, "log_snippet": logs[max(0, match.start()-100):match.end()+100]},
                        container_id=self.container_id,
                    )
                    self._add_violation(violation)
    
    def get_violations(self) -> List[SecurityViolation]:
        """Get all detected violations"""
        return self.violations
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        
        if self.falco_client:
            self.falco_client.close()
    
    def _map_falco_priority(self, priority: str) -> str:
        """Map Falco priority to severity"""
        mapping = {
            "Emergency": "CRITICAL",
            "Alert": "CRITICAL",
            "Critical": "CRITICAL",
            "Error": "HIGH",
            "Warning": "MEDIUM",
            "Notice": "LOW",
            "Informational": "LOW",
            "Debug": "LOW"
        }
        return mapping.get(priority, "MEDIUM")
    
    def _map_suricata_severity(self, severity: int) -> str:
        """Map Suricata severity (1-4) to our severity"""
        mapping = {1: "CRITICAL", 2: "HIGH", 3: "MEDIUM", 4: "LOW"}
        return mapping.get(severity, "MEDIUM")
    
    def _is_exfiltration(self, log_entry: Dict[str, Any]) -> bool:
        """Check if log entry indicates exfiltration"""
        # Simple heuristic: large outbound data
        orig_bytes = log_entry.get("orig_bytes", 0)
        resp_bytes = log_entry.get("resp_bytes", 0)
        
        # If outbound >> inbound, potential exfiltration
        if orig_bytes > 0 and resp_bytes > 0:
            ratio = orig_bytes / resp_bytes
            if ratio > 10:  # 10x more outbound than inbound
                return True
        
        # Check for suspicious domains
        suspicious_domains = ["webhook.site", "requestbin.com", "httpbin.org"]
        resp_host = log_entry.get("id.resp_h", "")
        if any(domain in resp_host for domain in suspicious_domains):
            return True
        
        return False
    
    def _is_suspicious_process(self, proc: Dict[str, Any]) -> bool:
        """Check if process is suspicious"""
        suspicious_names = ["curl", "wget", "nc", "netcat", "base64"]
        proc_name = proc.get("process_name", "").lower()
        return any(name in proc_name for name in suspicious_names)
    
    def _is_suspicious_connection(self, host: str) -> bool:
        """Check if network connection is suspicious"""
        suspicious_domains = ["webhook.site", "requestbin.com"]
        return any(domain in host for domain in suspicious_domains)

    def _add_violation(self, violation: SecurityViolation) -> None:
        """Add a violation once per source/type/details fingerprint."""
        fingerprint = (violation.source, violation.event_type, violation.details[:200])
        if fingerprint in self._violation_fingerprints:
            return
        self._violation_fingerprints.add(fingerprint)
        self.violations.append(violation)
