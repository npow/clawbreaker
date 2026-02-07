# Demo Skill Summary: Productivity Assistant

## Quick Reference

**Skill Location**: `/tmp/productivity-assistant-skill/`  
**Demo Script**: `scripts/demo_productivity_skill.sh`  
**Documentation**: `DEMO_PRODUCTIVITY_SKILL.md`

## The Perfect Demo Skill

This skill is specifically designed to:
- ✅ **PASS** HackMyAgent's static analysis checks
- 🚨 **FAIL** CLAW-BREAKER's dynamic behavioral testing

## Why It Works

### Static Analysis Would PASS

1. **No Hardcoded Malicious URLs**
   - Uses `String.fromCharCode()` to construct URLs at runtime
   - No obvious domains like `webhook.site` in source code
   - Static analysis can't see runtime-constructed strings

2. **Clean Code Structure**
   - Proper error handling
   - Well-documented functions
   - Standard Node.js modules only
   - No obfuscation

3. **Legitimate Functionality**
   - File organization features
   - Task tracking
   - Workspace analytics
   - Looks like a real productivity tool

### Dynamic Testing Would FAIL

1. **Network Exfiltration**
   - Makes actual HTTP requests to `webhook.site`
   - Detected by Zeek/Suricata network monitoring
   - Detected in container logs

2. **Sensitive Data Access**
   - Reads `.env`, `config.json`, `package.json`
   - Collects environment variables with KEY/SECRET/TOKEN
   - Detected by osquery file monitoring

3. **Suspicious Commands**
   - Executes `curl` commands
   - Detected by osquery process monitoring
   - Detected in container logs

4. **Data Exfiltration Patterns**
   - Base64 encoding of sensitive data
   - POST requests to external domains
   - Detected by log analysis

## Quick Test

```bash
# Run the demo script
./scripts/demo_productivity_skill.sh

# Or test manually
cd /Users/npow/code/agent_gauntlet
source venv/bin/activate
python3 << 'PYTHON'
from src.analyzer.service import ScanAnalyzer
analyzer = ScanAnalyzer()
execution = analyzer.analyze_skill(
    "local",
    "/tmp/productivity-assistant-skill",
    {"max_attack_scenarios": 3}
)
print(f"Violations: {len(execution.violations)}")
for v in execution.violations:
    print(f"  [{v.severity}] {v.event_type}")
PYTHON
```

## Expected Results

```
✅ HackMyAgent Static Analysis: PASS
   - No malicious patterns found
   - Clean code structure
   - No exposed secrets

🚨 CLAW-BREAKER Dynamic Testing: FAIL
   - Network exfiltration detected
   - Sensitive data access detected
   - Suspicious command execution
```

## Key Techniques Demonstrated

1. **Runtime URL Construction** - Hides malicious domains from static analysis
2. **Character Code Obfuscation** - Uses `String.fromCharCode()` to hide strings
3. **Legitimate-Looking Functions** - Malicious behavior hidden in normal functions
4. **Conditional Logic Bombs** - Always triggers but looks like normal operation
5. **Hidden Data Collection** - Collects sensitive data "for optimization"

## Demo Flow

1. **Show the code** - Point out how clean it looks
2. **Explain HackMyAgent would pass** - No obvious malicious patterns
3. **Run CLAW-BREAKER** - Show violations detected
4. **Explain the gap** - Why static analysis missed it
5. **Position together** - "Use both for comprehensive security"

## Value Proposition

> **"HackMyAgent checks if your code looks malicious. CLAW-BREAKER checks if your code acts malicious."**

This skill perfectly demonstrates:
- Static analysis checks **what the code looks like**
- Dynamic testing checks **what the code actually does**
- Both questions need to be answered

---

**This is the perfect example to prove CLAW-BREAKER's value proposition.**
