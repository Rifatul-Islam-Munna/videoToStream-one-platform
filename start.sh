#!/bin/bash

echo "🎬 Starting Video Streaming Service..."

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
mkdir -p uploads processed

echo "📁 Created necessary directories..."

# Build and start services
echo "🚀 Building and starting services..."
docker-compose up --build -d

echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
docker-compose ps

echo ""
echo "✅ Video Streaming Service is ready!"
echo ""
echo "📡 API Endpoints:"
echo "   - Main API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo "   - Health Check: http://localhost:8000/health"
echo ""
echo "🗄️  MinIO Console:"
echo "   - Console: http://localhost:9001"
echo "   - Username: minioadmin"
echo "   - Password: minioadmin"
echo ""
echo "📝 Usage Examples:"
echo "   Upload video: POST http://localhost:8000/upload"
echo "   List videos: GET http://localhost:8000/videos"
echo "   Delete video: DELETE http://localhost:8000/delete/{video_id}"
echo ""
echo "🛑 To stop: docker-compose down"