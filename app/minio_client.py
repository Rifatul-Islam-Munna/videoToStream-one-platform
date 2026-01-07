import os
from datetime import timedelta
from minio import Minio
from minio.error import S3Error
import logging

logger = logging.getLogger(__name__)

class MinIOClient:
    def __init__(self):
        self.endpoint = os.getenv("MINIO_ENDPOINT", "minio:9000")
        self.external_endpoint = os.getenv("MINIO_EXTERNAL_ENDPOINT", "localhost:9000")
        self.access_key = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
        self.secret_key = os.getenv("MINIO_SECRET_KEY", "minioadmin")
        self.bucket_name = os.getenv("MINIO_BUCKET", "videos")
        self.use_ssl = os.getenv("MINIO_USE_SSL", "false").lower() == "true"
        
        self.client = Minio(
            self.endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.use_ssl
        )
        
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
                logger.info(f"Bucket '{self.bucket_name}' created successfully")
        except S3Error as e:
            logger.error(f"Error creating bucket: {e}")
            raise
    
    def upload_file(self, file_path: str, object_name: str, content_type: str = "video/mp4"):
        try:
            self.client.fput_object(
                self.bucket_name,
                object_name,
                file_path,
                content_type=content_type
            )
            logger.info(f"File '{object_name}' uploaded successfully")
            return True
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            return False
    
    def delete_file(self, object_name: str):
        try:
            self.client.remove_object(self.bucket_name, object_name)
            logger.info(f"File '{object_name}' deleted successfully")
            return True
        except S3Error as e:
            logger.error(f"Error deleting file: {e}")
            return False
    
    def get_presigned_url(self, object_name: str, expires=3600 * 24):  # 24 hours
        try:
            url = self.client.presigned_get_object(
                self.bucket_name,
                object_name,
                expires=timedelta(seconds=expires)
            )
            # Replace internal endpoint with external endpoint for browser access
            if self.endpoint in url:
                protocol = "https" if self.use_ssl else "http"
                url = url.replace(f"{protocol}://{self.endpoint}", f"{protocol}://{self.external_endpoint}")
            return url
        except S3Error as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None
    
    def file_exists(self, object_name: str):
        try:
            self.client.stat_object(self.bucket_name, object_name)
            return True
        except S3Error:
            return False
    
    def delete_hls_files(self, playlist_filename: str):
        """Delete all HLS files (playlist + segments)"""
        try:
            deleted_count = 0
            
            # Delete playlist file
            try:
                self.client.remove_object(self.bucket_name, playlist_filename)
                deleted_count += 1
                logger.info(f"Deleted playlist: {playlist_filename}")
            except S3Error:
                pass  # File might not exist
            
            # Delete all segment files
            segments_prefix = playlist_filename.replace('.m3u8', '_segments') + '/'
            try:
                objects = self.client.list_objects(self.bucket_name, prefix=segments_prefix)
                for obj in objects:
                    self.client.remove_object(self.bucket_name, obj.object_name)
                    deleted_count += 1
                logger.info(f"Deleted {deleted_count} HLS files for {playlist_filename}")
                return True
            except S3Error as e:
                logger.error(f"Error deleting segments: {e}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting HLS files: {e}")
            return False
    
    def get_presigned_hls_url(self, object_name: str, expires=3600 * 24):
        """Get presigned URL for HLS files with proper content type handling"""
        return self.get_presigned_url(object_name, expires)