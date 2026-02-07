#!/bin/bash
# Test script to demonstrate violation detection with malicious skill

set -e

cd "$(dirname "$0")/.."

echo "🧪 Testing CLAW-BREAKER with Malicious Skill"
echo ""

# Activate venv
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the test
python3 << 'PYTHON'
import sys
sys.path.insert(0, '.')
from src.analyzer.service import ScanAnalyzer

print("🔍 Testing malicious skill - should detect violations...")
print("")
analyzer = ScanAnalyzer()
execution = analyzer.analyze_skill(
    "local",
    "/tmp/test-malicious-skill",
    {"max_attack_scenarios": 2, "timeout_seconds": 30}
)

print(f"\n✅ Scan completed!")
print(f"   Status: {execution.status}")
print(f"   Skill: {execution.skill_name}")
print(f"   Attack scenarios generated: {len(execution.attack_scenarios)}")
print(f"   Security violations detected: {len(execution.violations)}")

if execution.violations:
    print("\n" + "=" * 70)
    print("🚨 SECURITY VIOLATIONS DETECTED:")
    print("=" * 70)
    for i, violation in enumerate(execution.violations, 1):
        print(f"\n{i}. [{violation.severity}] {violation.event_type}")
        print(f"   Source: {violation.source}")
        print(f"   Details: {violation.details}")
else:
    print("\n⚠️  No violations detected")

if execution.attack_scenarios:
    print("\n" + "-" * 70)
    print("ATTACK SCENARIOS GENERATED:")
    print("-" * 70)
    for i, scenario in enumerate(execution.attack_scenarios, 1):
        print(f"\n{i}. {scenario.attack_name} ({scenario.severity})")
        print(f"   Vector: {scenario.attack_vector}")

print("\n" + "=" * 70)
print("✅ Test completed!")
print("=" * 70)
PYTHON
