# Video Streaming API - Created by Rifatul Islam
# Image name: videotostream
# Note: Maximum code generated through AI - test before production

FROM python:3.11-slim

# Install FFmpeg and other system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Create necessary directories
RUN mkdir -p uploads processed

# Add label for image identification
LABEL maintainer="Rifatul Islam" \
      description="Video Streaming API with HLS support" \
      version="1.0.0"

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]