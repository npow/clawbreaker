#!/bin/bash
# Start all CLAW-BREAKER services

set -e

echo "🚀 Starting CLAW-BREAKER Services..."
echo ""

cd "$(dirname "$0")/.."

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

# Start core services
echo "📦 Starting core services (PostgreSQL, Redis, MinIO)..."
docker-compose -f docker/docker-compose.yml up -d postgres redis minio

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 5

# Start Cuckoo (if available)
echo "🔬 Starting Cuckoo Sandbox..."
if docker-compose -f docker/docker-compose.yml up -d cuckoo-api 2>/dev/null; then
    echo "✓ Cuckoo started"
else
    echo "⚠️  Cuckoo failed to start (may need additional setup)"
fi

# Start Falco (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🛡️  Starting Falco (Linux detected)..."
    if docker-compose -f docker/docker-compose.yml up -d falco 2>/dev/null; then
        echo "✓ Falco started"
    else
        echo "⚠️  Falco failed to start (check logs)"
    fi
else
    echo "⚠️  Skipping Falco (requires Linux kernel)"
fi

# Show status
echo ""
echo "📊 Service Status:"
docker-compose -f docker/docker-compose.yml ps

echo ""
echo "✅ Services started!"
echo ""
echo "API: http://localhost:8000"
echo "Cuckoo: http://localhost:8090"
echo "MinIO: http://localhost:9001"
echo ""
echo "Check logs: docker-compose -f docker/docker-compose.yml logs -f"
