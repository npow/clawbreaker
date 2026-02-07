# No Fallbacks Policy

## Policy

**CLAW-BREAKER operates in STRICT MODE by default - no fallbacks allowed.**

All required tools MUST be available and working. The system will fail fast if:
- Gemini API is not accessible
- Cuckoo Sandbox is not running
- Falco is not available (when required)
- osquery is not configured (when required)

## Why No Fallbacks?

Fallbacks mask real issues:
- Hide configuration problems
- Give false sense of security
- Prevent proper debugging
- Lead to incorrect results

## Required Tools

### 1. Gemini API (REQUIRED)
- **Purpose**: Generate attack scenarios
- **Check**: `scripts/check_tools.sh` or `ToolAvailabilityChecker.check_gemini_api()`
- **Failure**: Scan cannot proceed without attack scenarios

### 2. Cuckoo Sandbox (REQUIRED)
- **Purpose**: Execute skills in isolated environment
- **Check**: `ToolAvailabilityChecker.check_cuckoo_api()`
- **Failure**: Cannot execute skills without sandbox

### 3. Falco (REQUIRED for production)
- **Purpose**: Runtime security monitoring
- **Check**: `ToolAvailabilityChecker.check_falco()`
- **Failure**: Cannot detect violations without monitoring
- **Note**: Requires Linux host (see FALCO_DOCKER_SETUP.md)

### 4. osquery (REQUIRED for production)
- **Purpose**: Process/network/file monitoring
- **Check**: Installed in sandbox containers
- **Failure**: Limited visibility without osquery

## Falco in Docker

**YES, Falco CAN run in Docker**, but:

### ✅ Works On:
- Linux host with Docker
- Linux VMs (AWS, GCP, Azure)
- Linux containers on Linux hosts

### ❌ Limited On:
- macOS Docker Desktop (limited kernel access)
- Windows Docker Desktop (no kernel access)

### Solution for macOS:
1. Use Linux VM (Multipass, UTM, VirtualBox)
2. Use remote Linux host
3. Use cloud Linux instance
4. Run Falco in cloud and connect via gRPC

## Validation

Before running scans, validate tools:

```bash
# Check all tools
./scripts/check_tools.sh

# Or programmatically
from src.config.validation import ToolAvailabilityChecker
ToolAvailabilityChecker.ensure_tools_available()
```

## Error Messages

When tools are missing, you'll get clear error messages:

```
CLAWBreakerException: Required tools not available:
  - Gemini API: GEMINI_API_KEY not set in .env
  - Cuckoo Sandbox: Cuckoo API not accessible at http://localhost:8090
  - Falco: Falco check error: connection refused
```

## Development Mode

If you need to develop without all tools:

1. Set `STRICT_MODE=false` in `.env` (not recommended)
2. Use mock implementations for testing
3. Set up proper tools for integration testing

## Production

In production, ALL tools MUST be available:
- No exceptions
- No fallbacks
- Fail fast if unavailable

This ensures:
- Accurate results
- Proper security monitoring
- Reliable vulnerability detection
