"""Falco gRPC client for real-time event collection"""

import grpc
import logging
from typing import Iterator, Dict, Any, Optional
import json

from ..config import settings
from ..utils.exceptions import SecurityMonitorError


try:
    # Try to import Falco gRPC stubs
    # These would be generated from Falco's protobuf definitions
    # For MVP, we'll use a simple gRPC client
    import falco_output_pb2
    import falco_output_pb2_grpc
    FALCO_AVAILABLE = True
except ImportError:
    FALCO_AVAILABLE = False
    # We'll use a fallback HTTP/JSON approach if gRPC stubs aren't available


class FalcoClient:
    """Client for Falco gRPC output"""
    
    def __init__(self, endpoint: Optional[str] = None):
        self.endpoint = endpoint or settings.falco_grpc_endpoint or "localhost:5060"
        self.channel = None
        self.stub = None
        self._logger = logging.getLogger(__name__)
    
    def connect(self):
        """Connect to Falco gRPC endpoint"""
        try:
            self.channel = grpc.insecure_channel(self.endpoint)
            if FALCO_AVAILABLE:
                self.stub = falco_output_pb2_grpc.OutputServiceStub(self.channel)
            else:
                # Fallback: use HTTP API if available
                self._use_http_fallback()
        except Exception as e:
            raise SecurityMonitorError(f"Failed to connect to Falco: {e}") from e
    
    def _use_http_fallback(self):
        """Fallback to HTTP API if gRPC not available"""
        # Falco also supports HTTP output
        # For MVP, we'll read from Falco logs or use HTTP endpoint
        self._logger.info("using falco log fallback endpoint=%s", self.endpoint)
    
    def get_events(self, container_id: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        """
        Get Falco events (optionally filtered by container)
        
        Args:
            container_id: Optional container ID to filter events
            
        Yields:
            Falco event dictionaries
        """
        if not self.stub and not FALCO_AVAILABLE:
            # Read from Falco logs as fallback
            yield from self._read_falco_logs(container_id)
            return
        
        try:
            # Subscribe to Falco events
            request = falco_output_pb2.Request()
            if container_id:
                request.container_id = container_id
            
            for response in self.stub.Subscribe(request):
                event = self._parse_falco_event(response)
                if event:
                    yield event
        except grpc.RpcError as e:
            raise SecurityMonitorError(f"Falco gRPC error: {e}") from e
    
    def _read_falco_logs(self, container_id: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        """Read Falco events from log files (fallback)"""
        import os
        log_path = settings.falco_log_path or "/var/log/falco/falco.log"
        
        if not os.path.exists(log_path):
            return
        
        try:
            with open(log_path, "r") as f:
                # Read last N lines
                lines = f.readlines()[-100:]  # Last 100 lines
                for line in lines:
                    try:
                        # Parse Falco JSON log format
                        event = json.loads(line)
                        if container_id:
                            # Filter by container
                            event_container = event.get("container", {}).get("id", "")
                            if container_id not in event_container:
                                continue
                        yield event
                    except json.JSONDecodeError:
                        continue
        except Exception as exc:
            self._logger.debug("failed reading falco logs err=%s", exc)
    
    def _parse_falco_event(self, response) -> Optional[Dict[str, Any]]:
        """Parse Falco gRPC response to event dict"""
        if not FALCO_AVAILABLE:
            return None
        
        try:
            # Parse Falco output response
            event = {
                "time": response.time,
                "rule": response.rule,
                "priority": response.priority,
                "output": response.output,
                "source": response.source,
                "tags": list(response.tags),
            }
            
            # Parse JSON output if available
            try:
                output_json = json.loads(response.output)
                event.update(output_json)
            except json.JSONDecodeError:
                pass
            
            return event
        except Exception:
            return None
    
    def close(self):
        """Close gRPC channel"""
        if self.channel:
            self.channel.close()
