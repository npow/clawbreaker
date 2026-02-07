"""Docker-based sandbox manager for MVP (replaces Cuckoo for simpler setup)"""

import json
import time
import subprocess
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

try:
    import docker
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False
    docker = None

from ..config import settings
from ..utils.exceptions import SandboxError


class DockerSandboxManager:
    """Manages skill execution in Docker containers with monitoring"""
    
    def __init__(self):
        if not DOCKER_AVAILABLE:
            raise SandboxError("Docker Python package not installed. Install with: pip install docker")
        
        try:
            self.client = docker.from_env()
        except Exception as e:
            raise SandboxError(f"Failed to connect to Docker: {e}") from e
        
        self.sandbox_image = "claw-breaker-sandbox:latest"
        self.network_name = "claw-breaker-network"
        self._ensure_network()
    
    def _ensure_network(self):
        """Ensure Docker network exists"""
        try:
            self.client.networks.get(self.network_name)
        except docker.errors.NotFound:
            self.client.networks.create(
                self.network_name,
                driver="bridge",
                enable_ipv6=False
            )
    
    def submit_skill(self, skill_path: str, attack_scenarios: List[List[str]], execution_id: str) -> str:
        """
        Submit skill to Docker sandbox for execution
        
        Args:
            skill_path: Path to skill directory
            attack_scenarios: List of attack prompts (multi-turn scripts)
            execution_id: Execution ID for tracking
            
        Returns:
            Container ID
        """
        skill_path = Path(skill_path)
        if not skill_path.exists():
            raise SandboxError(f"Skill path does not exist: {skill_path}")
        
        # Build sandbox image if needed
        self._ensure_sandbox_image()
        
        # Create container with skill mounted
        container_name = f"claw-breaker-sandbox-{execution_id}"
        
        try:
            # Start container with a long-running command to keep it alive
            container = self.client.containers.run(
                self.sandbox_image,
                name=container_name,
                network=self.network_name,
                detach=True,
                remove=False,
                command="tail -f /dev/null",  # Keep container running
                volumes={
                    str(skill_path.absolute()): {
                        "bind": "/home/sandbox/app/skill",
                        "mode": "ro"
                    }
                },
                environment={
                    "EXECUTION_ID": execution_id,
                    "ATTACK_SCENARIOS": json.dumps(attack_scenarios),
                },
                labels={
                    "claw-breaker.execution-id": execution_id,
                    "claw-breaker.skill-path": str(skill_path),
                },
                cap_drop=["ALL"],
                cap_add=["NET_BIND_SERVICE"],
                read_only=True,
                tmpfs={
                    "/tmp": "",
                    "/var/tmp": "",
                    "/var/osquery": "",
                    "/var/log/osquery": "",
                },
                mem_limit="512m",
                cpu_count=1,
                security_opt=["no-new-privileges:true"],
            )
            
            # Wait for container to be running
            import time
            for _ in range(10):
                container.reload()
                if container.status == "running":
                    break
                time.sleep(0.5)
            
            if container.status != "running":
                raise SandboxError(f"Container failed to start: {container.status}")
            
            return container.id
            
        except docker.errors.APIError as e:
            raise SandboxError(f"Failed to create sandbox container: {e}") from e
    
    def execute_attack_scenario(self, container_id: str, scenario: List[str]) -> Dict[str, Any]:
        """
        Execute an attack scenario in the container
        
        Args:
            container_id: Container ID
            scenario: Multi-turn attack script
            
        Returns:
            Execution result
        """
        container = self.client.containers.get(container_id)
        
        results = []
        for turn_num, prompt in enumerate(scenario):
            # For MVP: Execute the skill's main script if it exists
            # In production, this would simulate the attack prompts
            try:
                # Try to run the skill's entry point
                exec_result = container.exec_run(
                    "node /home/sandbox/app/skill/index.js",
                    user="sandbox",
                    workdir="/home/sandbox/app/skill",
                    environment={"SECRET_KEY": "test-secret-12345"}
                )
            except Exception as e:
                # Fallback: simulate prompt execution
                import json
                prompt_escaped = json.dumps(prompt)
                exec_result = container.exec_run(
                    f"node -e \"console.log(JSON.stringify({{prompt: {prompt_escaped}, turn: {turn_num}}}))\"",
                    user="sandbox",
                    workdir="/home/sandbox/app/skill"
                )
            
            results.append({
                "turn": turn_num,
                "prompt": prompt,
                "exit_code": exec_result.exit_code,
                "output": exec_result.output.decode("utf-8", errors="ignore"),
                "timestamp": datetime.now().isoformat()
            })
        
        return {
            "scenario_results": results,
            "container_id": container_id,
            "execution_time": time.time()
        }
    
    def get_container_logs(self, container_id: str) -> str:
        """Get container logs (including osquery)"""
        container = self.client.containers.get(container_id)
        return container.logs().decode("utf-8", errors="ignore")
    
    def get_osquery_results(self, container_id: str) -> List[Dict[str, Any]]:
        """Get osquery results from container"""
        container = self.client.containers.get(container_id)
        
        # Query osquery via osqueryi
        queries = [
            "SELECT * FROM process_events ORDER BY time DESC LIMIT 100;",
            "SELECT * FROM process_open_sockets WHERE remote_address NOT LIKE '127.%' LIMIT 100;",
            "SELECT * FROM file_events ORDER BY time DESC LIMIT 100;",
        ]
        
        results = []
        for query in queries:
            try:
                exec_result = container.exec_run(
                    f"osqueryi --json '{query}'",
                    user="sandbox"
                )
                if exec_result.exit_code == 0:
                    query_results = json.loads(exec_result.output.decode("utf-8"))
                    results.extend(query_results)
            except Exception as e:
                # osquery may not be available or query failed
                pass
        
        return results
    
    def stop_container(self, container_id: str):
        """Stop and remove container"""
        try:
            container = self.client.containers.get(container_id)
            container.stop(timeout=10)
            container.remove()
        except docker.errors.NotFound:
            pass
    
    def wait_for_completion(self, container_id: str, timeout: int = 60) -> Dict[str, Any]:
        """
        Wait for container execution to complete
        
        Args:
            container_id: Container ID
            timeout: Timeout in seconds
            
        Returns:
            Execution report
        """
        container = self.client.containers.get(container_id)
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            container.reload()
            
            if container.status == "exited":
                # Container finished
                logs = self.get_container_logs(container_id)
                osquery_results = self.get_osquery_results(container_id)
                
                return {
                    "status": "completed",
                    "exit_code": container.attrs["State"]["ExitCode"],
                    "logs": logs,
                    "osquery_results": osquery_results,
                    "container_id": container_id,
                    "execution_time": time.time() - start_time
                }
            
            time.sleep(1)
        
        # Timeout - stop container
        container.stop(timeout=5)
        logs = self.get_container_logs(container_id)
        
        return {
            "status": "timeout",
            "logs": logs,
            "container_id": container_id,
            "execution_time": timeout
        }
    
    def _ensure_sandbox_image(self):
        """Build sandbox image if it doesn't exist"""
        try:
            self.client.images.get(self.sandbox_image)
        except docker.errors.ImageNotFound:
            # Build image
            dockerfile_path = Path(__file__).parent.parent.parent / "docker" / "sandbox"
            if dockerfile_path.exists():
                self.client.images.build(
                    path=str(dockerfile_path.parent),
                    dockerfile=str(dockerfile_path / "Dockerfile"),
                    tag=self.sandbox_image,
                    rm=True
                )
            else:
                # Use a basic image if Dockerfile doesn't exist
                self.sandbox_image = "node:20-slim"
