#!/bin/bash

# AI Feedback Analyzer Deployment Script

set -e

echo "🚀 Deploying AI Feedback Analyzer..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️ .env file not found. Copying from .env.example"
    cp .env.example .env
    echo "📝 Please edit .env file with your configuration"
    exit 1
fi

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo "🏃 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check if services are running
echo "🔍 Checking service health..."

if ! curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "❌ Backend service is not responding"
    exit 1
fi

if ! curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "❌ Dashboard service is not responding"
    exit 1
fi

echo "✅ All services are running!"

echo ""
echo "🎉 AI Feedback Analyzer is now running!"
echo ""
echo "📊 Dashboard: http://localhost:3000"
echo "🔧 API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "🤖 n8n: http://localhost:5678 (admin/admin123)"
echo ""
echo "📁 Widget demo: frontend/widget/index.html"
echo ""
echo "🔧 To get started:"
echo "1. Visit the dashboard and create an account"
echo "2. Get your API key"
echo "3. Test the widget with your API key"
echo ""
echo "📖 For more information, see README.md"