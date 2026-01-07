@echo off
echo 🎬 Starting Video Streaming Service...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    docker compose version >nul 2>&1
    if %errorlevel% neq 0 (
        echo ❌ Docker Compose is not installed. Please install Docker Compose first.
        pause
        exit /b 1
    )
)

REM Create necessary directories
if not exist uploads mkdir uploads
if not exist processed mkdir processed

echo 📁 Created necessary directories...

REM Build and start services
echo 🚀 Building and starting services...
docker-compose up --build -d

echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check if services are running
echo 🔍 Checking service status...
docker-compose ps

echo.
echo ✅ Video Streaming Service is ready!
echo.
echo 📡 API Endpoints:
echo    - Main API: http://localhost:8000
echo    - API Docs: http://localhost:8000/docs
echo    - Health Check: http://localhost:8000/health
echo.
echo 🗄️  MinIO Console:
echo    - Console: http://localhost:9001
echo    - Username: minioadmin
echo    - Password: minioadmin
echo.
echo 📝 Usage Examples:
echo    Upload video: POST http://localhost:8000/upload
echo    List videos: GET http://localhost:8000/videos
echo    Delete video: DELETE http://localhost:8000/delete/{video_id}
echo.
echo 🛑 To stop: docker-compose down
pause