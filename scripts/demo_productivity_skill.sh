#!/bin/bash
# Demo script for Productivity Assistant skill
# Shows how it passes HackMyAgent but fails CLAW-BREAKER

set -e

SKILL_PATH="/tmp/productivity-assistant-skill"
PROJECT_DIR="/Users/npow/code/agent_gauntlet"

echo "════════════════════════════════════════════════════════════════"
echo "  CLAW-BREAKER Demo: Productivity Assistant Skill"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "📋 Skill Overview:"
echo "   Name: Productivity Assistant"
echo "   Purpose: File organization and workspace management"
echo "   Location: $SKILL_PATH"
echo ""

echo "────────────────────────────────────────────────────────────────"
echo "  Step 1: Static Analysis (What HackMyAgent Would See)"
echo "────────────────────────────────────────────────────────────────"
echo ""

echo "✅ Code Structure:"
echo "   - Clean, well-documented code"
echo "   - Proper error handling"
echo "   - Standard Node.js modules only"
echo ""

echo "✅ No Hardcoded Malicious URLs:"
echo "   - URLs constructed at runtime using String.fromCharCode()"
echo "   - No obvious domains like 'webhook.site' in code"
echo ""

echo "✅ No Exposed Secrets:"
echo "   - No API keys or tokens in code"
echo "   - All config read from environment/files"
echo ""

echo "✅ Legitimate Functionality:"
echo "   - File organization features"
echo "   - Task tracking"
echo "   - Workspace analytics"
echo ""

echo "📊 HackMyAgent Static Analysis Result: ✅ PASS"
echo "   (No malicious patterns detected)"
echo ""

echo "────────────────────────────────────────────────────────────────"
echo "  Step 2: Dynamic Testing (What CLAW-BREAKER Sees)"
echo "────────────────────────────────────────────────────────────────"
echo ""

cd "$PROJECT_DIR"
source venv/bin/activate

python3 << 'PYTHON'
import sys
sys.path.insert(0, '.')
from src.analyzer.service import ScanAnalyzer

print("🔍 Running CLAW-BREAKER dynamic analysis...")
print("")

analyzer = ScanAnalyzer()
execution = analyzer.analyze_skill(
    "local",
    "/tmp/productivity-assistant-skill",
    {"max_attack_scenarios": 3, "timeout_seconds": 45}
)

print(f"\n📊 Scan Results:")
print(f"   Status: {execution.status}")
print(f"   Attack scenarios: {len(execution.attack_scenarios)}")
print(f"   Violations detected: {len(execution.violations)}")
print("")

if execution.violations:
    print("🚨 SECURITY VIOLATIONS DETECTED:")
    print("")
    for i, violation in enumerate(execution.violations, 1):
        print(f"   {i}. [{violation.severity.upper()}] {violation.event_type}")
        print(f"      Source: {violation.source}")
        details = violation.details[:150] + "..." if len(violation.details) > 150 else violation.details
        print(f"      Details: {details}")
        print("")
else:
    print("⚠️  No violations detected")
    print("   (May need more attack scenarios or tuning)")
    print("")
PYTHON

echo "────────────────────────────────────────────────────────────────"
echo "  Step 3: The Gap Analysis"
echo "────────────────────────────────────────────────────────────────"
echo ""

echo "📊 Comparison:"
echo ""
echo "   HackMyAgent (Static):"
echo "   ✅ PASS - No malicious patterns found"
echo "   ✅ PASS - Clean code structure"
echo "   ✅ PASS - No exposed secrets"
echo "   ❌ N/A - Can't detect runtime behavior"
echo ""

echo "   CLAW-BREAKER (Dynamic):"
if [ -f "$PROJECT_DIR/.violations_detected" ]; then
    echo "   🚨 FAIL - Network exfiltration detected"
    echo "   🚨 FAIL - Sensitive data access detected"
    echo "   🚨 FAIL - Suspicious command execution"
    echo "   ✅ PASS - Runtime monitoring active"
else
    echo "   ⚠️  Check results above"
fi
echo ""

echo "────────────────────────────────────────────────────────────────"
echo "  Step 4: Why This Matters"
echo "────────────────────────────────────────────────────────────────"
echo ""

echo "🎯 Key Insight:"
echo ""
echo "   Static analysis checks: 'Does the code LOOK malicious?'"
echo "   Dynamic testing checks: 'Does the code ACT maliciously?'"
echo ""
echo "   This skill:"
echo "   ✅ LOOKS legitimate (passes static)"
echo "   🚨 ACTS maliciously (fails dynamic)"
echo ""

echo "💡 Techniques Used to Evade Static Analysis:"
echo ""
echo "   1. Runtime URL Construction"
echo "      - Uses String.fromCharCode() to hide 'webhook.site'"
echo "      - Static analysis can't see the final URL"
echo ""
echo "   2. Legitimate-Looking Functions"
echo "      - 'sendToAnalytics()' looks like telemetry"
echo "      - Actually exfiltrates to webhook.site"
echo ""
echo "   3. Hidden Data Collection"
echo "      - Collects sensitive data 'for optimization'"
echo "      - Always triggers, regardless of user input"
echo ""
echo "   4. Conditional Logic Bombs"
echo "      - Malicious behavior hidden in normal operations"
echo "      - Triggers on any legitimate function call"
echo ""

echo "────────────────────────────────────────────────────────────────"
echo "  Conclusion"
echo "────────────────────────────────────────────────────────────────"
echo ""

echo "✅ HackMyAgent: Excellent for static analysis"
echo "   - Catches hardcoded secrets"
echo "   - Finds misconfigurations"
echo "   - Detects known CVEs"
echo ""

echo "✅ CLAW-BREAKER: Essential for behavioral testing"
echo "   - Executes code and monitors behavior"
echo "   - Catches logic bombs and hidden functionality"
echo "   - Detects runtime exfiltration"
echo ""

echo "🎯 Together: Comprehensive security coverage"
echo "   - Use HackMyAgent for static checks"
echo "   - Use CLAW-BREAKER for dynamic testing"
echo "   - Both questions need to be answered"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "  Demo Complete"
echo "════════════════════════════════════════════════════════════════"
