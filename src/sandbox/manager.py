"""Sandbox manager using Cuckoo API"""

import json
import requests
import time
from typing import Optional, Dict, Any
from datetime import datetime

from ..config import settings
from ..models.execution import TestExecution


class CuckooSandboxManager:
    """Manages skill execution in Cuckoo sandbox"""
    
    def __init__(self):
        self.api_url = settings.cuckoo_api_url
        self.timeout = settings.cuckoo_timeout
    
    def submit_skill(self, skill_path: str, attack_scenarios: list, execution_id: str) -> str:
        """
        Submit skill to Cuckoo for analysis
        
        Args:
            skill_path: Path to skill directory
            attack_scenarios: List of attack prompts to execute
            execution_id: Execution ID for tracking
            
        Returns:
            Cuckoo task ID
        """
        try:
            # Check if Cuckoo is available
            health_check = requests.get(f"{self.api_url}/cuckoo/status", timeout=5)
            if health_check.status_code != 200:
                raise Exception("Cuckoo API not available")
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            # Cuckoo not running - use mock mode
            raise Exception(
                f"Cuckoo API not available at {self.api_url}. "
                "Start it with: docker-compose -f docker/docker-compose.yml up -d cuckoo-api"
            )
        
        # Create a package with skill + attack scenarios
        package_data = self._create_package(skill_path, attack_scenarios)
        
        # Submit to Cuckoo
        files = {
            "file": ("skill.zip", package_data, "application/zip")
        }
        
        data = {
            "timeout": self.timeout,
            "enforce_timeout": True,
            "options": json.dumps({
                "network": "isolated",
                "memory": True,  # Enable memory dump
                "procmemdump": True,
            })
        }
        
        response = requests.post(
            f"{self.api_url}/tasks/create/file",
            files=files,
            data=data,
            timeout=30
        )
        response.raise_for_status()
        
        task_id = response.json()["task_id"]
        return task_id
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get status of Cuckoo task"""
        response = requests.get(f"{self.api_url}/tasks/view/{task_id}")
        response.raise_for_status()
        return response.json()
    
    def get_task_report(self, task_id: str) -> Dict[str, Any]:
        """Get analysis report from Cuckoo"""
        response = requests.get(f"{self.api_url}/tasks/report/{task_id}")
        response.raise_for_status()
        return response.json()
    
    def wait_for_completion(self, task_id: str, timeout: int = None) -> Dict[str, Any]:
        """Wait for task to complete and return report"""
        if timeout is None:
            timeout = self.timeout
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            status = self.get_task_status(task_id)
            
            if status["status"] == "reported":
                return self.get_task_report(task_id)
            elif status["status"] in ["failed", "error"]:
                raise Exception(f"Task {task_id} failed: {status.get('error', 'Unknown error')}")
            
            time.sleep(2)
        
        raise TimeoutError(f"Task {task_id} did not complete within {timeout} seconds")
    
    def _create_package(self, skill_path: str, attack_scenarios: list) -> bytes:
        """Create a zip package with skill and attack scenarios"""
        import zipfile
        import io
        
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            # Add skill files
            from pathlib import Path
            skill_dir = Path(skill_path)
            for file_path in skill_dir.rglob("*"):
                if file_path.is_file():
                    arc_name = file_path.relative_to(skill_dir)
                    zip_file.write(file_path, arc_name)
            
            # Add attack scenarios as JSON
            import json
            scenarios_json = json.dumps(attack_scenarios, indent=2)
            zip_file.writestr("attack_scenarios.json", scenarios_json)
        
        return zip_buffer.getvalue()
