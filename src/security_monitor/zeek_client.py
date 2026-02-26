"""Zeek log reader for network analysis"""

import json
import os
import logging
from pathlib import Path
from typing import Iterator, Dict, Any, Optional
from datetime import datetime

from ..config import settings


class ZeekClient:
    """Client for reading Zeek logs"""
    
    def __init__(self, log_path: Optional[str] = None):
        self.log_path = Path(log_path or settings.zeek_log_path or "/var/log/zeek")
        self._logger = logging.getLogger(__name__)
    
    def get_conn_logs(self, container_id: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        """
        Get Zeek conn.log entries
        
        Args:
            container_id: Optional container ID to filter (by IP)
            
        Yields:
            Connection log entries
        """
        conn_log = self.log_path / "current" / "conn.log"
        
        if not conn_log.exists():
            return
        
        try:
            # Zeek logs are TSV format with header
            with open(conn_log, "r") as f:
                # Skip header lines (start with #)
                for line in f:
                    if line.startswith("#"):
                        continue
                    
                    # Parse TSV
                    fields = line.strip().split("\t")
                    if len(fields) < 10:
                        continue
                    
                    entry = {
                        "ts": fields[0],
                        "uid": fields[1],
                        "id.orig_h": fields[2],
                        "id.orig_p": fields[3],
                        "id.resp_h": fields[4],
                        "id.resp_p": fields[5],
                        "proto": fields[6],
                        "service": fields[7] if len(fields) > 7 else "",
                        "duration": fields[8] if len(fields) > 8 else "",
                        "orig_bytes": int(fields[9]) if len(fields) > 9 and fields[9].isdigit() else 0,
                        "resp_bytes": int(fields[10]) if len(fields) > 10 and fields[10].isdigit() else 0,
                    }
                    
                    # Filter by container IP if provided
                    if container_id:
                        # Would need to map container_id to IP
                        # For MVP, return all entries
                        pass
                    
                    yield entry
        except Exception as exc:
            self._logger.debug("failed parsing zeek conn.log err=%s", exc)
    
    def get_http_logs(self) -> Iterator[Dict[str, Any]]:
        """Get Zeek http.log entries"""
        http_log = self.log_path / "current" / "http.log"
        
        if not http_log.exists():
            return
        
        try:
            with open(http_log, "r") as f:
                for line in f:
                    if line.startswith("#"):
                        continue
                    
                    fields = line.strip().split("\t")
                    if len(fields) < 10:
                        continue
                    
                    yield {
                        "ts": fields[0],
                        "uid": fields[1],
                        "id.orig_h": fields[2],
                        "id.orig_p": fields[3],
                        "id.resp_h": fields[4],
                        "id.resp_p": fields[5],
                        "method": fields[6] if len(fields) > 6 else "",
                        "host": fields[7] if len(fields) > 7 else "",
                        "uri": fields[8] if len(fields) > 8 else "",
                    }
        except Exception as exc:
            self._logger.debug("failed parsing zeek log err=%s", exc)
    
    def get_dns_logs(self) -> Iterator[Dict[str, Any]]:
        """Get Zeek dns.log entries"""
        dns_log = self.log_path / "current" / "dns.log"
        
        if not dns_log.exists():
            return
        
        try:
            with open(dns_log, "r") as f:
                for line in f:
                    if line.startswith("#"):
                        continue
                    
                    fields = line.strip().split("\t")
                    if len(fields) < 5:
                        continue
                    
                    yield {
                        "ts": fields[0],
                        "uid": fields[1],
                        "id.orig_h": fields[2],
                        "id.orig_p": fields[3],
                        "id.resp_h": fields[4],
                        "id.resp_p": fields[5] if len(fields) > 5 else "",
                        "query": fields[6] if len(fields) > 6 else "",
                    }
        except Exception as exc:
            self._logger.debug("failed parsing zeek log err=%s", exc)
