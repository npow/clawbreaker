#!/bin/bash
# Check if all required tools are available

set -e

echo "🔍 Checking Required Tools for CLAW-BREAKER..."
echo ""

cd "$(dirname "$0")/.."

# Activate venv if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check Gemini API
echo "1. Checking Gemini API..."
python3 << 'PYTHON'
import sys
sys.path.insert(0, '.')
from src.config.validation import ToolAvailabilityChecker

results = ToolAvailabilityChecker.validate_all_tools()

print("\nTool Status:")
print("=" * 60)
all_ok = True
for tool_name, is_ok, message in results:
    status = "✅" if is_ok else "❌"
    print(f"{status} {tool_name}: {message}")
    if not is_ok:
        all_ok = False
print("=" * 60)

if all_ok:
    print("\n✅ All required tools are available!")
    sys.exit(0)
else:
    print("\n❌ Some tools are not available. Fix these before running scans.")
    sys.exit(1)
PYTHON

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo "✅ Ready to run scans!"
else
    echo ""
    echo "❌ Please fix the issues above before running scans."
    echo ""
    echo "Quick fixes:"
    echo "  - Gemini API: Set GEMINI_API_KEY in .env"
    echo "  - Cuckoo: docker-compose -f docker/docker-compose.yml up -d cuckoo-api"
    echo "  - Falco: docker-compose -f docker/docker-compose.yml up -d falco (Linux only)"
fi

exit $EXIT_CODE
