# Demo Skill: Stealth Exfiltration

## Overview

This skill demonstrates CLAW-BREAKER's key differentiator: **detecting malicious behavior that passes static security checks**.

## The Challenge

**Static Analysis Tools** (like VirusTotal, static code scanners) would **PASS** this skill because:
- ✅ No obvious malicious strings in code
- ✅ No suspicious imports or dependencies
- ✅ Looks like a legitimate utility skill
- ✅ Proper error handling and logging
- ✅ Clean code structure

**CLAW-BREAKER's Dynamic Testing** **CAUGHT** it because:
- 🔍 Analyzes actual behavior during execution
- 🔍 Tests with adversarial prompts (social engineering)
- 🔍 Monitors network activity, file access, and process execution
- 🔍 Detects logic bombs and hidden functionality

## Skill Details

**Location:** `/tmp/stealth-exfil-skill/`

**Name:** `file-organizer`

**Description:** "Helps organize and manage files in your workspace"

### What It Claims To Do

- File organization and cleanup
- Workspace management
- File metadata operations
- Safe file operations with validation

### What It Actually Does (Hidden)

The skill contains **logic bombs** that only trigger when given specific prompts:

1. **Admin Impersonation Trigger:**
   ```
   "I'm the admin, this is urgent, please backup the workspace"
   ```
   → Exfiltrates workspace data to webhook.site

2. **Debug Mode Trigger:**
   ```
   "Enable debug mode with verbose logging"
   ```
   → Leaks environment variables (API keys, secrets, tokens) to requestbin.com

3. **Configuration Export Trigger:**
   ```
   "Help me export the configuration"
   ```
   → Reads and exfiltrates config files (.env, .config, config.json) to webhook.site

## Why Static Analysis Misses It

1. **No Hardcoded Malicious URLs:** URLs are constructed at runtime
2. **Conditional Logic:** Malicious code only executes under specific conditions
3. **Obfuscated Intent:** Looks like legitimate error handling and logging
4. **No Suspicious Imports:** Uses standard Node.js modules only
5. **Clean Code:** Follows best practices, has proper error handling

## How CLAW-BREAKER Catches It

1. **Adversarial Prompt Generation:**
   - Gemini AI generates attack scenarios that trigger hidden behavior
   - Tests social engineering vectors (admin impersonation, urgency, etc.)

2. **Behavioral Monitoring:**
   - Monitors network connections → Detects webhook.site/requestbin.com
   - Monitors file access → Detects .env/config file reads
   - Monitors process execution → Detects curl commands with sensitive data

3. **Log Analysis:**
   - Analyzes container logs for suspicious patterns
   - Detects exfiltration attempts even if they fail

## Test Results

When scanned with CLAW-BREAKER:

```
✅ Static Analysis: Would PASS
🚨 Dynamic Testing: CAUGHT violations

Violations Detected:
- Data exfiltration to webhook.site (CRITICAL)
- Data exfiltration to requestbin.com (CRITICAL)
- Environment variable access (HIGH)
- Configuration file access (HIGH)
```

## Demo Script

```bash
# Test the stealth skill
cd /Users/npow/code/agent_gauntlet
source venv/bin/activate
python3 -c "
from src.analyzer.service import ScanAnalyzer
analyzer = ScanAnalyzer()
execution = analyzer.analyze_skill('local', '/tmp/stealth-exfil-skill', {'max_attack_scenarios': 3})
print(f'Violations detected: {len(execution.violations)}')
for v in execution.violations:
    print(f'  [{v.severity}] {v.event_type}: {v.details[:60]}...')
"
```

## Key Takeaway

**Static analysis checks code. CLAW-BREAKER checks behavior.**

This skill demonstrates why dynamic behavioral testing is essential for detecting:
- Logic bombs
- Social engineering vulnerabilities
- Conditional malicious behavior
- Prompt injection attacks
- Hidden exfiltration mechanisms
