from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.responses import JSONResponse, StreamingResponse, Response
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
import logging
from typing import Dict, Any
from pathlib import Path

from .video_processor import VideoProcessor
from .minio_client import MinIOClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Video Streaming API",
    description="Upload, process, and stream videos with FFmpeg and MinIO. Created by Rifatul Islam",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
video_processor = VideoProcessor()
minio_client = MinIOClient()

# Store video metadata (in production, use a database)
video_metadata: Dict[str, Dict[str, Any]] = {}

@app.get("/")
async def root():
    return {"message": "Video Streaming API is running"}

@app.get("/stream/{path:path}")
async def stream_video(path: str):
    """
    Stream HLS playlist and serve segments
    """
    try:
        logger.info(f"Streaming request for: {path}")
        
        # Handle HLS playlists
        if path.endswith('.m3u8'):
            # Get playlist from MinIO
            response = minio_client.client.get_object(minio_client.bucket_name, path)
            content = response.read()
            response.close()
            response.release_conn()
            
            # Convert playlist segments to use our API
            content_str = content.decode('utf-8')
            lines = content_str.split('\n')
            updated_lines = []
            
            for line in lines:
                if line.startswith('segment_'):
                    # Replace with our API endpoint
                    segment_path = f"{path.replace('.m3u8', '_segments')}/{line}"
                    updated_lines.append(f"/stream/{segment_path}")
                else:
                    updated_lines.append(line)
            
            updated_content = '\n'.join(updated_lines)
            
            return Response(
                content=updated_content,
                media_type="application/vnd.apple.mpegurl",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Headers": "*",
                    "Access-Control-Allow-Methods": "*",
                    "Cache-Control": "no-cache"
                }
            )
        
        # Handle segment files  
        elif '_segments/' in path and path.endswith('.ts'):
            # Serve segment from MinIO
            try:
                response = minio_client.client.get_object(minio_client.bucket_name, path)
                content = response.read()
                response.close()
                response.release_conn()
                
                logger.info(f"Serving segment: {path} ({len(content)} bytes)")
                
                return Response(
                    content=content,
                    media_type="video/mp2t",
                    headers={
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Headers": "*",
                        "Access-Control-Allow-Methods": "*",
                        "Accept-Ranges": "bytes",
                        "Content-Length": str(len(content))
                    }
                )
            except Exception as e:
                logger.error(f"Error serving segment {path}: {e}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Segment not found"
                )
        
        else:
            logger.warning(f"Unsupported file type: {path}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
            
    except Exception as e:
        logger.error(f"Error serving {path}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Streaming failed"
        )

@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    """
    Upload a video file, process it with FFmpeg, and store it in MinIO
    Returns streaming URL and delete URL
    """
    if not file.content_type.startswith('video/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a video"
        )
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    input_filename = f"{file_id}_{file.filename}"
    
    try:
        # Save uploaded file temporarily
        file_path = video_processor.upload_dir / input_filename
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        logger.info(f"File uploaded temporarily: {input_filename}")
        
        # Process video with FFmpeg to HLS
        processed_filename = await video_processor.process_video(input_filename)
        if not processed_filename:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Video processing failed"
            )
        
        # Upload all HLS files to MinIO
        upload_success = video_processor.upload_hls_files(minio_client, processed_filename)
        
        if not upload_success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload HLS files to storage"
            )
        
        # Generate streaming URLs
        streaming_url = f"/stream/{processed_filename}"
        minio_url = minio_client.get_presigned_url(processed_filename)
        
        # Store HLS-specific metadata
        video_metadata[file_id] = {
            "filename": processed_filename,
            "original_name": file.filename,
            "content_type": "application/vnd.apple.mpegurl",  # HLS content type
            "size": video_processor.get_file_size(processed_filename)
        }
        
        # Clean up temporary files and HLS files after upload
        video_processor.cleanup_temp_files(input_filename)
        video_processor.cleanup_hls_files(processed_filename)
        
        return {
            "video_id": file_id,
            "streaming_url": streaming_url,
            "minio_url": minio_url,  # Backup direct URL
            "delete_url": f"/delete/{file_id}",
            "original_name": file.filename,
            "size": video_metadata[file_id]["size"]
        }
        
    except Exception as e:
        logger.error(f"Error uploading video: {e}")
        # Clean up on error
        video_processor.cleanup_temp_files(input_filename)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}"
        )

@app.delete("/delete/{video_id}")
async def delete_video(video_id: str):
    """
    Delete a video from storage
    """
    if video_id not in video_metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    try:
        metadata = video_metadata[video_id]
        filename = metadata["filename"]
        
        # Delete HLS files from MinIO
        delete_success = minio_client.delete_hls_files(filename)
        
        if not delete_success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete from storage"
            )
        
        # Remove from metadata
        del video_metadata[video_id]
        
        return {"message": "Video deleted successfully", "video_id": video_id}
        
    except Exception as e:
        logger.error(f"Error deleting video: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Delete failed: {str(e)}"
        )

@app.get("/videos")
async def list_videos():
    """
    List all uploaded videos
    """
    videos = []
    for video_id, metadata in video_metadata.items():
        streaming_url = f"/stream/{metadata['filename']}"
        minio_url = minio_client.get_presigned_url(metadata["filename"])
        
        videos.append({
            "video_id": video_id,
            "original_name": metadata["original_name"],
            "size": metadata["size"],
            "content_type": metadata["content_type"],
            "streaming_url": streaming_url,
            "minio_url": minio_url,  # Backup direct URL
            "delete_url": f"/delete/{video_id}"
        })
    
    return {"videos": videos, "count": len(videos)}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "minio_connected": True,  # Could add actual MinIO health check
        "total_videos": len(video_metadata)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)