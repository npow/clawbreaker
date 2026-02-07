"""Application configuration using Pydantic Settings"""

from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    model_config = ConfigDict(extra="ignore", env_file=".env", case_sensitive=False)
    """Application settings loaded from environment variables"""
    
    # Application
    app_name: str = "claw-breaker"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    api_reload: bool = True
    
    # Database
    database_url: str = "postgresql://clawbreaker:password@localhost:5432/clawbreaker"
    database_pool_size: int = 10
    database_max_overflow: int = 20
    
    # Redis (for Celery)
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    # Object Storage (S3-compatible)
    s3_endpoint: str = "http://localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_bucket: str = "claw-breaker-reports"
    s3_region: str = "us-east-1"
    s3_use_ssl: bool = False
    
    # Google Gemini API (REQUIRED - no fallbacks)
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"  # Use models/gemini-2.5-flash
    gemini_thinking_level: str = "high"
    gemini_max_retries: int = 3
    gemini_timeout: int = 30
    
    # Strict mode - fail if tools unavailable
    strict_mode: bool = True  # No fallbacks, tools MUST be available
    
    # Sandbox Configuration
    sandbox_type: str = "docker"  # "docker" or "cuckoo"
    cuckoo_api_url: str = "http://localhost:8090"
    cuckoo_timeout: int = 60
    
    # Docker Sandbox
    docker_sandbox_image: str = "claw-breaker-sandbox:latest"
    docker_network_name: str = "claw-breaker-network"
    
    # Security Monitoring
    falco_grpc_endpoint: str = "localhost:5060"
    falco_log_path: str = "/var/log/falco/falco.log"
    osquery_socket_path: str = "/var/osquery/osquery.sock"
    zeek_log_path: str = "/var/log/zeek"
    suricata_log_path: str = "/var/log/suricata"
    
    # Scan Configuration
    scan_max_attack_scenarios: int = 10
    scan_default_timeout: int = 60
    scan_severity_threshold: str = "MEDIUM"
    
    # Security
    api_key_header: str = "X-API-Key"
    api_keys: str = "dev-key-123,test-key-456"
    rate_limit_per_minute: int = 60
    cors_origins: str = "http://localhost:3000,http://localhost:8000"
    
    # Feature Flags
    feature_websocket_streaming: bool = True
    feature_exploit_generation: bool = True


# Global settings instance
settings = Settings()
