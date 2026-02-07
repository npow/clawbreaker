"""Configuration validation - ensure required tools are available"""

import requests
from typing import List, Tuple

from .settings import settings
from ..utils.exceptions import CLAWBreakerException


class ToolAvailabilityChecker:
    """Check if required security tools are available"""
    
    @staticmethod
    def check_gemini_api() -> Tuple[bool, str]:
        """Check if Gemini API is accessible"""
        if not settings.gemini_api_key or settings.gemini_api_key == "your_gemini_api_key_here":
            return False, "GEMINI_API_KEY not set in .env"
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.gemini_api_key)
            
            # Use the correct model name format (Gemini API expects "models/name")
            model_name = settings.gemini_model
            if not model_name.startswith("models/"):
                model_name = f"models/{model_name}"
            
            # Verify model exists
            available_models = genai.list_models()
            model_names = [m.name for m in available_models]
            
            if model_name not in model_names:
                # Try to find a similar model
                similar = [m for m in model_names if "flash" in m.lower() and ("2.5" in m or "2.0" in m)]
                if similar:
                    model_name = similar[0]  # Use first available flash model
                else:
                    return False, f"Model '{settings.gemini_model}' not found. Available: {', '.join([m.replace('models/', '') for m in model_names[:5]])}"
            
            model = genai.GenerativeModel(model_name=model_name)
            # Quick test call - use a safe prompt
            try:
                response = model.generate_content("Say hello", generation_config={"max_output_tokens": 5})
                # Check if response is valid (even if filtered by safety)
                if response and (response.text or response.candidates):
                    return True, f"Gemini API accessible (using {model_name})"
                else:
                    return False, "Gemini API returned invalid response"
            except Exception as api_err:
                # If it's a safety filter, API is still working
                if "finish_reason" in str(api_err) or "safety" in str(api_err).lower():
                    return True, f"Gemini API accessible (using {model_name}, safety filters active)"
                raise
        except Exception as e:
            return False, f"Gemini API error: {str(e)}"
    
    @staticmethod
    def check_cuckoo_api() -> Tuple[bool, str]:
        """Check if Cuckoo API is accessible"""
        try:
            response = requests.get(
                f"{settings.cuckoo_api_url}/cuckoo/status",
                timeout=5
            )
            if response.status_code == 200:
                return True, "Cuckoo API accessible"
            else:
                return False, f"Cuckoo API returned status {response.status_code}"
        except requests.exceptions.ConnectionError:
            return False, f"Cuckoo API not accessible at {settings.cuckoo_api_url}. Start with: docker-compose -f docker/docker-compose.yml up -d cuckoo-api"
        except Exception as e:
            return False, f"Cuckoo API error: {str(e)}"
    
    @staticmethod
    def check_falco() -> Tuple[bool, str]:
        """Check if Falco is accessible"""
        try:
            import grpc
            # Try to connect to Falco gRPC
            # This is a simplified check - full implementation would use Falco gRPC client
            return False, "Falco check not fully implemented - requires gRPC client"
        except ImportError:
            return False, "grpc package not installed. Install with: pip install grpcio"
        except Exception as e:
            return False, f"Falco check error: {str(e)}"
    
    @staticmethod
    def validate_all_tools() -> List[Tuple[str, bool, str]]:
        """Validate all required tools"""
        from .settings import settings
        
        results = []
        
        # Check Gemini API
        gemini_ok, gemini_msg = ToolAvailabilityChecker.check_gemini_api()
        results.append(("Gemini API", gemini_ok, gemini_msg))
        
        # Check sandbox based on configuration
        if settings.sandbox_type == "docker":
            # Check Docker instead of Cuckoo
            try:
                import docker
                docker_client = docker.from_env()
                docker_client.ping()
                results.append(("Docker Sandbox", True, "Docker accessible"))
            except Exception as e:
                results.append(("Docker Sandbox", False, f"Docker not accessible: {e}"))
        else:
            # Check Cuckoo
            cuckoo_ok, cuckoo_msg = ToolAvailabilityChecker.check_cuckoo_api()
            results.append(("Cuckoo Sandbox", cuckoo_ok, cuckoo_msg))
        
        # Check Falco (optional for now)
        # falco_ok, falco_msg = ToolAvailabilityChecker.check_falco()
        # results.append(("Falco", falco_ok, falco_msg))
        
        return results
    
    @staticmethod
    def ensure_tools_available():
        """Ensure all required tools are available, raise exception if not"""
        if not settings.strict_mode:
            return  # Skip validation in non-strict mode
        
        results = ToolAvailabilityChecker.validate_all_tools()
        failures = [r for r in results if not r[1]]
        
        if failures:
            error_msg = "Required tools not available:\n"
            for tool_name, _, msg in failures:
                error_msg += f"  - {tool_name}: {msg}\n"
            error_msg += "\nFix these issues before running scans."
            raise CLAWBreakerException(error_msg)
