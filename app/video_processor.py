import os
import uuid
import subprocess
import asyncio
from pathlib import Path
from typing import Optional
import logging
import shutil

logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self):
        self.upload_dir = Path("uploads")
        self.processed_dir = Path("processed")
        
        # Ensure directories exist
        self.upload_dir.mkdir(exist_ok=True)
        self.processed_dir.mkdir(exist_ok=True)
    
    async def process_video(self, input_file: str, output_filename: str = None) -> Optional[str]:
        """
        Process video using FFmpeg to generate HLS stream
        Returns the .m3u8 playlist filename
        """
        if output_filename is None:
            video_id = uuid.uuid4().hex
            output_filename = f"{video_id}.m3u8"
        else:
            # Remove .mp4 extension if present and add .m3u8
            if output_filename.endswith('.mp4'):
                output_filename = output_filename[:-4] + '.m3u8'
        
        input_path = self.upload_dir / input_file
        # HLS output path (just the playlist file)
        playlist_path = self.processed_dir / output_filename
        # Create directory for segments
        segments_dir = self.processed_dir / output_filename.replace('.m3u8', '_segments')
        segments_dir.mkdir(exist_ok=True)
        
        if not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            return None
        
        # FFmpeg command for HLS generation
        cmd = [
            'ffmpeg',
            '-i', str(input_path),
            # Video settings
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '22',  # Slightly better quality for HLS
            '-profile:v', 'baseline',  # Maximum compatibility
            '-level', '3.0',  # Compatible with most devices
            '-sc_threshold', '0',  # Disable scene change detection
            # Audio settings
            '-c:a', 'aac',
            '-b:a', '128k',
            '-ar', '48000',
            # HLS settings
            '-f', 'hls',
            '-hls_time', '6',  # 6-second segments
            '-hls_list_size', '0',  # Keep all segments in playlist
            '-hls_segment_filename', str(segments_dir / 'segment_%03d.ts'),
            '-hls_playlist_type', 'vod',  # Video on demand
            '-hls_flags', 'independent_segments',  # Better seeking
            str(playlist_path)
        ]
        
        try:
            logger.info(f"Processing video to HLS: {input_file} -> {output_filename}")
            
            # Run FFmpeg asynchronously
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                logger.error(f"FFmpeg HLS processing failed: {stderr.decode()}")
                # Clean up failed segments
                self._cleanup_hls_files(output_filename)
                return None
            
            logger.info(f"HLS processed successfully: {output_filename}")
            return output_filename
            
        except Exception as e:
            logger.error(f"Error processing HLS video: {e}")
            self._cleanup_hls_files(output_filename)
            return None
    
    def cleanup_temp_files(self, input_file: str):
        """Clean up temporary files after processing"""
        input_path = self.upload_dir / input_file
        try:
            if input_path.exists():
                input_path.unlink()
                logger.info(f"Cleaned up temporary file: {input_path}")
        except Exception as e:
            logger.error(f"Error cleaning up file {input_path}: {e}")
    
    def _cleanup_hls_files(self, playlist_filename: str):
        """Clean up HLS files (playlist and segments)"""
        try:
            # Remove playlist file
            playlist_path = self.processed_dir / playlist_filename
            if playlist_path.exists():
                playlist_path.unlink()
            
            # Remove segments directory
            segments_dir = self.processed_dir / playlist_filename.replace('.m3u8', '_segments')
            if segments_dir.exists():
                shutil.rmtree(segments_dir)
                logger.info(f"Cleaned up HLS files for {playlist_filename}")
        except Exception as e:
            logger.error(f"Error cleaning up HLS files {playlist_filename}: {e}")
    
    def get_file_size(self, filename: str) -> int:
        """Get total file size (playlist + segments) in bytes"""
        total_size = 0
        file_path = self.processed_dir / filename
        
        # Add playlist file size
        if file_path.exists():
            total_size += file_path.stat().st_size
        
        # Add all segment files
        segments_dir = self.processed_dir / filename.replace('.m3u8', '_segments')
        if segments_dir.exists():
            for segment_file in segments_dir.glob('*.ts'):
                total_size += segment_file.stat().st_size
        
        return total_size
    
    def upload_hls_files(self, minio_client, playlist_filename: str) -> bool:
        """Upload all HLS files (playlist + segments) to MinIO"""
        try:
            # Upload playlist file
            playlist_path = self.processed_dir / playlist_filename
            if playlist_path.exists():
                minio_client.upload_file(
                    str(playlist_path),
                    playlist_filename,
                    'application/vnd.apple.mpegurl'
                )
            
            # Upload all segment files
            segments_dir = self.processed_dir / playlist_filename.replace('.m3u8', '_segments')
            if segments_dir.exists():
                for segment_file in segments_dir.glob('*.ts'):
                    segment_object_name = f"{playlist_filename.replace('.m3u8', '_segments')}/{segment_file.name}"
                    minio_client.upload_file(
                        str(segment_file),
                        segment_object_name,
                        'video/mp2t'
                    )
            
            logger.info(f"All HLS files uploaded for {playlist_filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading HLS files: {e}")
            return False
    
    def cleanup_hls_files(self, playlist_filename: str):
        """Clean up HLS files after upload"""
        try:
            # Remove playlist file
            playlist_path = self.processed_dir / playlist_filename
            if playlist_path.exists():
                playlist_path.unlink()
            
            # Remove segments directory
            segments_dir = self.processed_dir / playlist_filename.replace('.m3u8', '_segments')
            if segments_dir.exists():
                shutil.rmtree(segments_dir)
                logger.info(f"Cleaned up HLS files after upload: {playlist_filename}")
        except Exception as e:
            logger.error(f"Error cleaning up HLS files {playlist_filename}: {e}")