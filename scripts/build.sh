#!/bin/bash

# LLM-Firewall Build Script
set -e

echo "🏗️  Building LLM-Firewall..."

# Backend build
echo "📦 Building backend..."
cd llm-firewall
python -m venv venv
source venv/bin/activate
pip install -q fastapi uvicorn pydantic pydantic-settings openai

# Initialize database
echo "🗄️  Initializing database..."
python -c "from backend.db.migrations import run_migrations; run_migrations()"

# Frontend build (if npm is available)
if command -v npm &> /dev/null; then
    echo "🎨 Building frontend..."
    cd frontend
    npm install
    npm run build
    cd ..
    
    # Create dist directory for static files
    mkdir -p backend/static
    cp -r frontend/dist/* backend/static/
fi

# Docker build
if command -v docker &> /dev/null; then
    echo "🐳 Building Docker image..."
    docker build -t llm-firewall:latest .
fi

echo "✅ Build complete!"
