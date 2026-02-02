#!/bin/bash

# OCR Document Processing System - Quick Start Script
# This script helps you get started with Docker deployment

set -e

echo "🚀 OCR Document Processing System - Docker Setup"
echo "=================================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Please edit .env file with your SAP BTP AI credentials before continuing!"
    echo ""
    echo "Required configuration:"
    echo "  - SAP_AUTH_URL"
    echo "  - SAP_CLIENT_ID" 
    echo "  - SAP_CLIENT_SECRET"
    echo "  - DEPLOYMENT_URL"
    echo "  - RESOURCE_GROUP_ID"
    echo ""
    read -p "Press Enter after you've configured the .env file..."
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p data logs backup_original_prompts

# Check if SAP credentials are configured
if grep -q "your-client-id" .env; then
    echo "⚠️  WARNING: It looks like you haven't configured your SAP BTP credentials yet."
    echo "   Please edit the .env file with your actual SAP BTP AI credentials."
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Please configure your .env file and run this script again."
        exit 1
    fi
fi

# Build and start the application
echo "🔨 Building Docker image..."
docker-compose build

echo "🚀 Starting OCR Document Processing System..."
docker-compose up -d

# Wait for the application to start
echo "⏳ Waiting for application to start..."
sleep 10

# Check if the application is running
if curl -f http://localhost:8000/health &> /dev/null; then
    echo ""
    echo "🎉 SUCCESS! OCR Document Processing System is running!"
    echo ""
    echo "📱 Access your application:"
    echo "   Web Interface: http://localhost:8000"
    echo "   Health Check:  http://localhost:8000/health"
    echo "   API Docs:      http://localhost:8000/docs"
    echo ""
    echo "🔐 Login Credentials:"
    echo "   Administrator: administrator / admin123"
    echo "   End User:      enduser / user123"
    echo ""
    echo "📊 System Features:"
    echo "   ✅ Universal bias-free prompts (96% bias reduction)"
    echo "   ✅ Supports JPEG, PNG images"
    echo "   ✅ Real-time bias monitoring"
    echo "   ✅ Semantic field recognition"
    echo ""
    echo "📋 Useful Commands:"
    echo "   View logs:     docker-compose logs -f"
    echo "   Stop system:   docker-compose down"
    echo "   Restart:       docker-compose restart"
    echo ""
    echo "📖 For more information, see DOCKER_DEPLOYMENT_GUIDE.md"
else
    echo ""
    echo "❌ Application failed to start properly."
    echo "📋 Troubleshooting steps:"
    echo "   1. Check logs: docker-compose logs"
    echo "   2. Verify .env configuration"
    echo "   3. Check SAP BTP connectivity"
    echo ""
    echo "📖 See DOCKER_DEPLOYMENT_GUIDE.md for detailed troubleshooting"
fi

echo ""
echo "🔧 Container Status:"
docker-compose ps
