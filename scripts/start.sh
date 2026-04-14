#!/bin/bash

# LLM-Firewall Startup Script
set -e

echo "🚀 Starting LLM-Firewall..."

# Create data directory if it doesn't exist
mkdir -p data logs

# Initialize database if needed
echo "📦 Initializing database..."
python -c "from backend.db.migrations import run_migrations; run_migrations()"

# Start the server
echo "🌐 Starting web server..."
exec python run_server.py
