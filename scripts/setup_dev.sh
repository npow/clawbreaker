#!/bin/bash
# Development setup script

set -e

echo "🚀 Setting up CLAW-BREAKER development environment..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3.11 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements-dev.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env and set your GEMINI_API_KEY"
fi

# Start Docker services
echo "🐳 Starting Docker services..."
docker-compose -f docker/docker-compose.yml up -d

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and set GEMINI_API_KEY"
echo "2. Run: source venv/bin/activate"
echo "3. Run: uvicorn src.main:app --reload"
echo "4. Visit: http://localhost:8000/docs"
