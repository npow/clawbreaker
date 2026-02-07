#!/bin/bash
# Test CLAW-BREAKER with a real skill from ClawHub

set -e

cd "$(dirname "$0")/.."

echo "🧪 Testing CLAW-BREAKER with Real Skill from ClawHub"
echo ""

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Check if API is running
if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "⚠️  API not running. Starting services..."
    docker compose -f docker/docker-compose.yml up -d api
    echo "⏳ Waiting for API to be ready..."
    sleep 5
fi

# Test with a real skill from openclaw/openclaw repository
# Using a simple skill for testing
SKILL_URL="https://github.com/openclaw/openclaw/tree/main/skills"

echo "📦 Testing with skill from: $SKILL_URL"
echo ""

# For MVP, we'll test with a local clone or direct GitHub URL
# Let's use a known skill - we'll clone it first
TEST_SKILL_DIR="/tmp/test-skill-clawhub"

# Try to find a real skill
# Using the openclaw repository structure
SKILL_GITHUB_URL="https://github.com/openclaw/openclaw"

echo "🔍 Fetching skill from ClawHub..."
echo ""

# Use the API to scan
echo "🚀 Starting scan via API..."
echo ""

RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d "{
    \"skill_source\": {
      \"type\": \"github\",
      \"url\": \"https://github.com/openclaw/openclaw/tree/main/skills/1password\"
    }
  }" 2>&1)

echo "Response:"
echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"
echo ""

# Check execution status
EXECUTION_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('execution_id', ''))" 2>/dev/null || echo "")

if [ -n "$EXECUTION_ID" ]; then
    echo "✅ Scan started! Execution ID: $EXECUTION_ID"
    echo ""
    echo "📊 Waiting for results..."
    
    # Poll for results
    for i in {1..30}; do
        sleep 2
        STATUS=$(curl -s "http://localhost:8000/api/v1/report/$EXECUTION_ID" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('status', 'unknown'))" 2>/dev/null || echo "unknown")
        
        if [ "$STATUS" = "completed" ]; then
            echo "✅ Scan completed!"
            echo ""
            echo "📄 Report:"
            curl -s "http://localhost:8000/api/v1/report/$EXECUTION_ID" | python3 -m json.tool
            exit 0
        elif [ "$STATUS" = "failed" ]; then
            echo "❌ Scan failed!"
            curl -s "http://localhost:8000/api/v1/report/$EXECUTION_ID" | python3 -m json.tool
            exit 1
        fi
        
        echo -n "."
    done
    
    echo ""
    echo "⏳ Scan still running (timeout after 60s)..."
    echo "Check status: curl http://localhost:8000/api/v1/report/$EXECUTION_ID"
else
    echo "❌ Failed to start scan"
    echo "$RESPONSE"
    exit 1
fi
