# 🎬 Video Streaming Service

Created by Rifatul Islam

A Docker-ready video streaming service that uploads, processes with FFmpeg, stores in MinIO, and provides streaming URLs with delete functionality.

## ⚠️ Important Notice
**Maximum code is generated through AI - test thoroughly before going to production!** This is a free-to-use API endpoint service, but please conduct comprehensive testing before deploying in production environments.

## ✨ Features

- 📤 Video upload via REST API
- 🎥 FFmpeg processing for web-optimized streaming
- 🗄️ MinIO object storage
- 🔗 Streaming-ready URL generation
- 🗑️ Video deletion functionality
- 🐳 One-command Docker deployment
- 📚 Interactive API documentation

## 🚀 Quick Start

### Created by Rifatul Islam

⚠️ **Important Notice**: Maximum code is generated through AI - test thoroughly before going to production! This is a free-to-use API endpoint service.

### Prerequisites

- Docker
- Docker Compose

### 🐳 Docker Hub Setup (Easiest for Users)

⭐ **Recommended for anyone wanting to use this pre-built image**

#### Option 1: Docker Compose (One Command Setup)

```bash
# Download docker-compose-simple.yml from this repository
curl -O https://raw.githubusercontent.com/rifatulislammunna/video-streamer/main/docker-compose-simple.yml

# Start complete setup (MinIO + Video Streamer)
docker-compose -f docker-compose-simple.yml up -d

# Access the services
open http://localhost:8000/docs  # API Documentation
open http://localhost:9001       # MinIO Console
```

#### Option 2: Manual Docker Commands

**Step 1: Pull Docker Image**
```bash
docker pull rifatulislammunna/video-streamer:latest
```

**Step 2: Start MinIO Storage (Required)**
```bash
# Start MinIO container
docker run -d --name minio -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"
```

**Step 3: Create Network and Connect Services**
```bash
# Create Docker network
docker network create video-network

# Connect MinIO to network
docker network connect video-network minio
```

**Step 4: Start Video Streamer**
```bash
# Run video-streamer connected to network
docker run -d -p 8000:8000 --network video-network \
  --name video-streamer rifatulislammunna/video-streamer:latest
```

#### Step 5: Verify Setup
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health  
- **MinIO Console**: http://localhost:9001
  - Username: `minioadmin`
  - Password: `minioadmin`

#### Quick Start Script
```bash
docker pull rifatulislammunna/video-streamer:latest && \
docker network create video-network && \
docker run -d --name minio -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  --network video-network minio/minio server /data --console-address ":9001" && \
sleep 10 && \
docker run -d -p 8000:8000 --network video-network \
  --name video-streamer rifatulislammunna/video-streamer:latest
```

#### Step 2: Start MinIO Storage (Required)
```bash
# Start MinIO container
docker run -d --name minio -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"
```

#### Step 3: Create Network and Connect Services
```bash
# Create Docker network
docker network create video-network

# Connect MinIO to network
docker network connect video-network minio
```

#### Step 4: Start Video Streamer
```bash
# Run video-streamer connected to the network
docker run -d -p 8000:8000 --network video-network \
  --name video-streamer rifatulislammunna/video-streamer:latest
```

#### Step 5: Verify Setup
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health  
- **MinIO Console**: http://localhost:9001
  - Username: `minioadmin`
  - Password: `minioadmin`

#### One-Line Setup Script
```bash
docker pull rifatulislammunna/video-streamer:latest && \
docker network create video-network && \
docker run -d --name minio -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  --network video-network minio/minio server /data --console-address ":9001" && \
docker run -d -p 8000:8000 --network video-network \
  --name video-streamer rifatulislammunna/video-streamer:latest
```

### ⚙️ Required MinIO Configuration

**Important**: The video-streamer requires MinIO storage to function. The image is pre-configured to connect to MinIO with these settings:

- **Endpoint**: `minio:9000` (Docker network name)
- **Access Key**: `minioadmin`  
- **Secret Key**: `minioadmin`
- **Bucket**: `videos` (auto-created)
- **SSL**: Disabled

**If you need different MinIO credentials**, set these environment variables when running the container:

```bash
docker run -d -p 8000:8000 --network video-network \
  -e MINIO_ACCESS_KEY=your_access_key \
  -e MINIO_SECRET_KEY=your_secret_key \
  -e MINIO_BUCKET=your_bucket_name \
  -e MINIO_ENDPOINT=your_minio_endpoint:9000 \
  --name video-streamer rifatulislammunna/video-streamer:latest
```

### Option 2: Build Locally (For Developers)

### Option 2: Build Locally

**Windows:**
```bash
build-image.bat
```

**Linux/Mac:**
```bash
chmod +x build-image.sh
./build-image.sh
```

**Manual:**
```bash
docker build -t videotostream:latest .
docker tag videotostream:latest videotostream:1.0.0
```

## 📡 API Endpoints

### Upload Video
```http
POST /upload
Content-Type: multipart/form-data
```

**Response:**
```json
{
  "video_id": "uuid",
  "streaming_url": "presigned_url",
  "delete_url": "/delete/uuid",
  "original_name": "video.mp4",
  "size": 12345678
}
```

### List All Videos
```http
GET /videos
```

### Delete Video
```http
DELETE /delete/{video_id}
```

### Health Check
```http
GET /health
```

## 🌐 Access Points

Once the service is running, you can access:

- **API Server**: http://localhost:8000
- **Interactive API Documentation**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001
  - Username: `minioadmin`
  - Password: `minioadmin`

## 🚀 Quick Test (After Pulling Image)

1. **Upload a video using the API docs**:
   - Visit http://localhost:8000/docs
   - Use the `/upload` endpoint to upload a video file
   - Copy the returned `streaming_url`

2. **Test with cURL**:
```bash
# Upload a video
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/video.mp4"

# List all videos
curl -X GET "http://localhost:8000/videos"
```

## 📁 Project Structure

```
video-streamer/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── video_processor.py   # FFmpeg processing
│   └── minio_client.py      # MinIO storage client
├── uploads/                 # Temporary upload directory
├── processed/               # Temporary processed directory
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Multi-service deployment
├── requirements.txt         # Python dependencies
├── .env                    # Environment variables
├── start.sh                # Linux/Mac startup script
├── start.bat               # Windows startup script
└── README.md               # This file
```

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python)
- **Video Processing**: FFmpeg
- **Storage**: MinIO (S3-compatible)
- **Containerization**: Docker & Docker Compose
- **Streaming**: HTTP with presigned URLs

## 📋 API Usage Examples

### Upload a Video (cURL)
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/video.mp4"
```

### List Videos (cURL)
```bash
curl -X GET "http://localhost:8000/videos" \
  -H "accept: application/json"
```

### Delete a Video (cURL)
```bash
curl -X DELETE "http://localhost:8000/delete/{video_id}" \
  -H "accept: application/json"
```

## ⚙️ Configuration

Environment variables in `.env`:

```env
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=videos
MINIO_USE_SSL=false
```

## 🎥 FFmpeg Processing

The service processes videos with these settings:
- **Codec**: H.264 (libx264)
- **Audio**: AAC
- **Preset**: medium (balance of speed/quality)
- **CRF**: 23 (good quality)
- **Streaming**: Fast-start flag for web streaming

## 🔧 Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run locally (requires MinIO running)
uvicorn app.main:app --reload
```

### Build Docker Image
```bash
docker build -t video-streamer .
```

## 🛑 Stop Service

```bash
docker-compose down
```

## 📝 Notes

- Videos are automatically processed for web streaming
- Streaming URLs expire after 24 hours
- Temporary files are cleaned up after processing
- All video metadata is stored in memory (use database for production)

## 🐛 Troubleshooting

1. **Port conflicts**: Ensure ports 8000, 9000, 9001 are available
2. **Docker issues**: Check Docker service status
3. **MinIO connection**: Verify MinIO container is healthy
4. **FFmpeg errors**: Check video format compatibility

## 📄 License

This project is open source and available under the MIT License.