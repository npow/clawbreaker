#!/bin/bash
# Setup script for MVP Docker environment

set -e

echo "🚀 Setting up CLAW-BREAKER MVP Docker Environment..."
echo ""

cd "$(dirname "$0")/.."

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p docker/zeek/logs docker/zeek/config
mkdir -p docker/suricata/logs docker/suricata/config docker/suricata/rules
mkdir -p docker/falco/logs
echo "✅ Directories created"
echo ""

# Build sandbox image
echo "🔨 Building sandbox image..."
if [ -f "docker/sandbox/Dockerfile" ]; then
    docker build -t claw-breaker-sandbox:latest -f docker/sandbox/Dockerfile docker/sandbox/
    echo "✅ Sandbox image built"
else
    echo "⚠️  Sandbox Dockerfile not found, skipping build"
fi
echo ""

# Start core services
echo "🐳 Starting core services..."
docker-compose -f docker/docker-compose.yml up -d postgres redis minio
echo "✅ Core services started"
echo ""

# Start security monitoring (may have limitations on macOS)
echo "🔒 Starting security monitoring..."
docker-compose -f docker/docker-compose.yml up -d falco zeek suricata 2>&1 | grep -v "WARNING" || true
echo "✅ Security monitoring started (check logs for macOS limitations)"
echo ""

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 5

# Check service status
echo "📊 Service Status:"
docker-compose -f docker/docker-compose.yml ps
echo ""

echo "✅ MVP Docker environment setup complete!"
echo ""
echo "Next steps:"
echo "  1. Check service logs: docker-compose -f docker/docker-compose.yml logs"
echo "  2. Start API: docker-compose -f docker/docker-compose.yml up -d api"
echo "  3. Run tool check: ./scripts/check_tools.sh"
echo ""
echo "Note: On macOS, Falco may have limited functionality. See MVP_DOCKER_SETUP.md for details."
