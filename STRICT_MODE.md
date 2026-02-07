# Strict Mode - No Fallbacks

## ✅ Changes Made

### 1. Removed All Fallbacks

**Before:**
- Gemini API fails → Use template scenarios ❌
- Cuckoo unavailable → Mock execution ❌
- Falco unavailable → Simulated violations ❌

**After:**
- Gemini API fails → **Raise BreakerError** ✅
- Cuckoo unavailable → **Raise SandboxError** ✅
- Falco unavailable → **Raise SecurityMonitorError** ✅

### 2. Added Tool Validation

New `ToolAvailabilityChecker` class:
- Validates Gemini API before scan
- Validates Cuckoo API before scan
- Validates Falco (when required)
- Fails fast with clear error messages

### 3. Strict Mode Setting

```python
# In settings.py
strict_mode: bool = True  # No fallbacks, tools MUST be available
```

## Falco in Docker

**YES, Falco CAN run in Docker!**

### ✅ Works On:
- **Linux host** with Docker (native)
- **Linux VMs** (AWS, GCP, Azure)
- **Linux containers** on Linux hosts

### ❌ Limited On:
- **macOS Docker Desktop** - Limited kernel access
- **Windows Docker Desktop** - No kernel access

### Solution for macOS:
1. Use Linux VM (Multipass, UTM, VirtualBox)
2. Use remote Linux host
3. Use cloud Linux instance
4. Run Falco in cloud, connect via gRPC

See `FALCO_DOCKER_SETUP.md` for details.

## Error Messages

When tools are missing, you get clear errors:

```
BreakerError: Gemini API failed: 404 models/gemini-3-flash not found. 
Ensure GEMINI_API_KEY is set and API is accessible.

SandboxError: Cuckoo API not available at http://localhost:8090. 
Start with: docker-compose -f docker/docker-compose.yml up -d cuckoo-api

CLAWBreakerException: Required tools not available:
  - Gemini API: GEMINI_API_KEY not set in .env
  - Cuckoo Sandbox: Cuckoo API not accessible
```

## Check Tools Before Scanning

```bash
# Check all tools
./scripts/check_tools.sh

# Or programmatically
from src.config.validation import ToolAvailabilityChecker
ToolAvailabilityChecker.ensure_tools_available()
```

## What Happens Now

1. **Before scan starts**: Validates all required tools
2. **If tool missing**: Raises exception immediately
3. **No fallbacks**: System fails fast with clear error
4. **User fixes issue**: Then retries scan

This ensures:
- ✅ Real issues are visible
- ✅ No false positives from fallbacks
- ✅ Proper debugging information
- ✅ Accurate vulnerability detection

## Files Updated

- `src/breaker/engine.py` - Removed fallback scenarios
- `src/analyzer/service.py` - Added tool validation, removed fallbacks
- `src/config/validation.py` - New tool availability checker
- `src/config/settings.py` - Added strict_mode setting
- `scripts/check_tools.sh` - Tool validation script

## Testing

```bash
# Test with missing tools (should fail)
unset GEMINI_API_KEY
python3 -c "from src.analyzer import ScanAnalyzer; ScanAnalyzer().analyze_skill('local', '/tmp/skill')"
# Should raise: BreakerError: GEMINI_API_KEY not set

# Test with tools available (should work)
export GEMINI_API_KEY=your_key
./scripts/check_tools.sh
# Should show all tools available
```
