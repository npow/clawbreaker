"""Suricata alert reader"""

import json
import logging
from pathlib import Path
from typing import Iterator, Dict, Any, Optional

from ..config import settings


class SuricataClient:
    """Client for reading Suricata alerts"""
    
    def __init__(self, log_path: Optional[str] = None):
        self.log_path = Path(log_path or settings.suricata_log_path or "/var/log/suricata")
        self._logger = logging.getLogger(__name__)
    
    def get_alerts(self, container_id: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        """
        Get Suricata alerts
        
        Args:
            container_id: Optional container ID to filter
            
        Yields:
            Alert dictionaries
        """
        # Suricata can output in JSON format
        alert_files = [
            self.log_path / "eve.json",  # JSON format
            self.log_path / "fast.log",  # Fast log format
        ]
        
        for alert_file in alert_files:
            if not alert_file.exists():
                continue
            
            try:
                with open(alert_file, "r") as f:
                    for line in f:
                        try:
                            alert = json.loads(line)
                            
                            # Filter by container if needed
                            if container_id:
                                # Would need to map container_id to IP
                                pass
                            
                            # Only yield actual alerts
                            if alert.get("event_type") == "alert":
                                yield alert
                        except json.JSONDecodeError:
                            # Try parsing fast.log format
                            if alert_file.name == "fast.log":
                                yield self._parse_fast_log(line)
            except Exception as exc:
                self._logger.debug("failed parsing suricata alerts file=%s err=%s", alert_file, exc)
    
    def _parse_fast_log(self, line: str) -> Dict[str, Any]:
        """Parse Suricata fast.log format"""
        # Fast log format: timestamp [**] [gid:sid:rev] [classification] [priority] message [**] [Classification: type] [Priority: n] {protocol} src_ip:src_port -> dst_ip:dst_port
        # Simplified parser for MVP
        parts = line.split("[**]")
        if len(parts) < 2:
            return {}
        
        return {
            "event_type": "alert",
            "alert": {
                "signature": parts[1].strip() if len(parts) > 1 else "",
                "severity": 3,  # Default
            },
            "timestamp": parts[0].strip() if parts else "",
        }
