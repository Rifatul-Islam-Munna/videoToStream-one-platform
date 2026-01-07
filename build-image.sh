#!/bin/bash
# Build script for videotostream Docker image
# Created by Rifatul Islam
# Note: Maximum code generated through AI - test before production

echo "🏗️  Building videotostream Docker image..."
docker build -t videotostream:latest .
docker tag videotostream:latest videotostream:1.0.0

echo "✅ Image built successfully!"
echo ""
echo "📦 Available tags:"
echo "  - videotostream:latest"
echo "  - videotostream:1.0.0"
echo ""
echo "🚀 To run the container:"
echo "  docker run -p 8000:8000 videotostream:latest"
echo ""
echo "⚠️  Remember: Test thoroughly before production use!"