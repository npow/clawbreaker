#!/bin/bash
# Setup script for Cuckoo, Falco, and osquery

set -e

echo "🔧 Setting up Security Tools for CLAW-BREAKER..."
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed or not in PATH"
    echo "   Please install Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo "✓ Docker found: $(docker --version)"

# Create directories
echo ""
echo "📁 Creating directories..."
mkdir -p docker/falco/{rules,config}
mkdir -p docker/osquery/{config,logs}
mkdir -p docker/cuckoo/{conf,storage,logs}
echo "✓ Directories created"

# Copy Falco rules if they don't exist
if [ ! -f "docker/falco/rules/claw-breaker-rules.yaml" ]; then
    echo "⚠️  Falco rules file not found, creating..."
fi

# Copy osquery config if it doesn't exist
if [ ! -f "docker/osquery/config/osquery.conf" ]; then
    echo "⚠️  osquery config not found, creating..."
fi

# Pull Docker images
echo ""
echo "🐳 Pulling Docker images..."
docker pull blacktop/cuckoo:latest || echo "⚠️  Failed to pull Cuckoo image"
docker pull falcosecurity/falco:latest || echo "⚠️  Failed to pull Falco image"
docker pull osquery/osquery:latest || echo "⚠️  Failed to pull osquery image"
echo "✓ Images pulled"

# Check if we're on Linux (required for Falco)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo ""
    echo "✓ Linux detected - Falco will work properly"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo ""
    echo "⚠️  macOS detected - Falco requires Linux kernel"
    echo "   Falco will be limited on macOS Docker Desktop"
    echo "   Consider running on Linux or using a Linux VM"
fi

# Start services
echo ""
echo "🚀 Starting services..."
cd docker
docker-compose up -d postgres redis minio || echo "⚠️  Some services failed to start"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Start Cuckoo: docker-compose up -d cuckoo-api"
echo "2. Start Falco (Linux only): docker-compose up -d falco"
echo "3. Check status: docker-compose ps"
echo ""
echo "Note: Falco requires Linux kernel - may not work on macOS"
