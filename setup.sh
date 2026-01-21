#!/bin/bash
# Quick setup script for the AI Agent Platform

set -e

echo "🚀 AI Agent Workflow Platform - Quick Setup"
echo "==========================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating .env file from template..."
    cp backend/.env.example backend/.env
    echo "⚠️  Please edit backend/.env with your configuration!"
fi

# Build images
echo "🔨 Building Docker images..."
docker compose -f docker/docker-compose.gpu.yml build

# Start services
echo "🚀 Starting services..."
docker compose -f docker/docker-compose.gpu.yml up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Run migrations
echo "📦 Running database migrations..."
docker exec ai-platform-api alembic upgrade head

echo ""
echo "✅ Setup Complete!"
echo ""
echo "Access the platform at:"
echo "  - API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Frontend: http://localhost:3000"
echo ""
echo "Default credentials:"
echo "  - Database: postgres / postgres"
echo "  - Redis: (no password)"
echo ""
echo "Next steps:"
echo "  1. Create a user account at /api/auth/register"
echo "  2. Create your first agent"
echo "  3. Build workflows with agents"
echo "  4. Execute and monitor"
echo ""
