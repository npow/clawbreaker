"""Custom exceptions for CLAW-BREAKER"""


class CLAWBreakerException(Exception):
    """Base exception for CLAW-BREAKER"""
    pass


class BreakerError(CLAWBreakerException):
    """Error in Breaker engine (attack scenario generation)"""
    pass


class SandboxError(CLAWBreakerException):
    """Error in sandbox execution"""
    pass


class SecurityMonitorError(CLAWBreakerException):
    """Error in security monitoring"""
    pass


class IngestionError(CLAWBreakerException):
    """Error in skill ingestion"""
    pass


class SkillIngestionError(IngestionError):
    """Alias for IngestionError (backward compatibility)"""
    pass
