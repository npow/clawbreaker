#!/bin/bash
# Start CLAW-BREAKER with Web UI

cd /Users/npow/code/agent_gauntlet

echo "🚀 Starting CLAW-BREAKER API with Web UI..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Check if API is already running
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port 8000 is already in use"
    echo "   Stop the existing server or use a different port"
    exit 1
fi

echo "📡 API will be available at: http://localhost:8000"
echo "🌐 Web UI will be available at: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start the API server
python3 -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
