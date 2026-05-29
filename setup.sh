#!/bin/bash
# Quick setup script for development

echo "🚀 AI Interview Simulator - Quick Start"
echo "========================================"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "✅ .env created. Please update with your OpenAI API key."
else
    echo "✅ .env file exists"
fi

# Check Docker
if command -v docker &> /dev/null; then
    echo "✅ Docker found"
    
    if command -v docker-compose &> /dev/null; then
        echo "✅ Docker Compose found"
        echo ""
        echo "🐳 Starting services with Docker Compose..."
        docker-compose up --build
    else
        echo "❌ Docker Compose not found. Please install Docker Compose."
        exit 1
    fi
else
    echo "❌ Docker not found. Please install Docker to run this project."
    exit 1
fi
