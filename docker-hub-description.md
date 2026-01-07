🎬 Video Streaming API with HLS Support

## 📋 Overview
Dockerized video streaming service that:
- ✅ Uploads videos via REST API
- 🎥 Processes with FFmpeg for web streaming
- 🗄️ Stores in MinIO object storage
- 📺 Serves HLS streams for web/mobile players
- 🗑️ Provides delete functionality

## 🚀 Quick Start

### Prerequisites
- Docker
- MinIO (automatically handled with docker-compose)

### One-Command Setup
```bash
# Create docker-compose-simple.yml with:
services:
  minio:
    image: minio/minio:latest
    ports: ["9000:9000", "9001:9001"]
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    command: server /data --console-address ":9001"

  video-streamer:
    image: rifatulislammunna/video-streamer:latest
    ports: ["8000:8000"]
    environment:
      MINIO_ENDPOINT: minio:9000
      MINIO_ACCESS_KEY: minioadmin
      MINIO_SECRET_KEY: minioadmin

# Start services
docker-compose up -d
```

## ⚙️ Required Configuration

**MinIO Connection (Required)**
This image requires MinIO storage to function. Default configuration:
- Endpoint: `minio:9000`
- Access Key: `minioadmin`
- Secret Key: `minioadmin`
- Bucket: `videos` (auto-created)

**Custom Configuration (Optional)**
```bash
docker run -e MINIO_ACCESS_KEY=your_key \
           -e MINIO_SECRET_KEY=your_secret \
           -e MINIO_ENDPOINT=your_endpoint:9000 \
           -e MINIO_BUCKET=your_bucket \
           rifatulislammunna/video-streamer:latest
```

## 📡 API Endpoints

- `GET /` - Service status
- `GET /docs` - Interactive API docs
- `GET /health` - Health check
- `POST /upload` - Upload video file
- `GET /videos` - List all videos
- `DELETE /delete/{video_id}` - Delete video
- `GET /stream/{path}` - HLS streaming

## 🌐 Access Points

After starting services:
- **API**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001
  - User: `minioadmin`
  - Pass: `minioadmin`

## 🎥 Features

- **HLS Streaming**: Converts videos to adaptive streaming format
- **FFmpeg Processing**: H.264/AAC optimization
- **REST API**: Upload, list, delete operations
- **Auto-cleanup**: Temporary files removed
- **Docker Ready**: Pre-configured environment

## 📝 Usage Example

```bash
# Upload a video
curl -X POST -F "file=@video.mp4" http://localhost:8000/upload

# Get streaming URL (from response)
# Stream with VLC: http://localhost:8000/stream/playlist.m3u8
```

## ⚠️ Important

- MinIO storage is required (not included in image)
- Default credentials: minioadmin/minioadmin
- Videos processed to HLS format for web streaming
- Suitable for development and testing

## 🏷️ Tags
- `latest` - Current stable version
- Size: ~1.2GB (includes FFmpeg)

Created by Rifatul Islam