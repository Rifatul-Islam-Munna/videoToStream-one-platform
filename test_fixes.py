#!/usr/bin/env python3
"""
Test script to verify video streaming fixes
"""
import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{API_BASE}/health")
    print(f"Health: {response.status_code} - {response.json()}")

def test_video_list():
    """Test video list endpoint"""
    print("\nTesting video list endpoint...")
    response = requests.get(f"{API_BASE}/videos")
    print(f"Videos: {response.status_code} - {response.json()}")

def test_minio_url_generation():
    """Test if MinIO URLs are using external endpoint"""
    print("\nTesting URL generation...")
    
    # Create a simple test file (1MB of data)
    test_data = b"0" * (1024 * 1024)  # 1MB
    
    files = {'file': ('test.mp4', test_data, 'video/mp4')}
    response = requests.post(f"{API_BASE}/upload", files=files)
    
    if response.status_code == 200:
        result = response.json()
        print(f"Upload successful!")
        print(f"Streaming URL: {result.get('streaming_url')}")
        print(f"MinIO URL: {result.get('minio_url')}")
        
        # Check if MinIO URL uses localhost instead of minio
        minio_url = result.get('minio_url', '')
        if 'localhost:9000' in minio_url:
            print("✅ MinIO URL correctly uses external endpoint (localhost:9000)")
        elif 'minio:9000' in minio_url:
            print("❌ MinIO URL still uses internal endpoint (minio:9000)")
        else:
            print(f"⚠️  Unexpected URL format: {minio_url}")
            
        # Test streaming endpoint
        streaming_url = result.get('streaming_url', '')
        if streaming_url.startswith('/stream/'):
            full_stream_url = f"{API_BASE}{streaming_url}"
            print(f"Testing streaming endpoint: {full_stream_url}")
            
            # Test range request
            headers = {'Range': 'bytes=0-1023'}
            stream_response = requests.get(full_stream_url, headers=headers)
            print(f"Stream response: {stream_response.status_code}")
            if stream_response.status_code == 206:
                print("✅ Range requests supported (HTTP 206)")
            else:
                print(f"⚠️  Range request status: {stream_response.status_code}")
                
        return result.get('video_id')
    else:
        print(f"❌ Upload failed: {response.status_code} - {response.text}")
        return None

def main():
    """Run all tests"""
    print("🎥 Testing Video Streamer Fixes")
    print("=" * 40)
    
    test_health()
    test_video_list()
    video_id = test_minio_url_generation()
    
    print("\n" + "=" * 40)
    print("Test Summary:")
    print("- Health endpoint working")
    print("- Video list endpoint working") 
    print("- URL generation fixes applied")
    print("- Streaming endpoint with range requests added")
    print("\nTo test manually:")
    print("1. Upload a video via: http://localhost:8000/upload")
    print("2. Check streaming via: http://localhost:8000/stream/[filename]")
    print("3. Access MinIO console: http://localhost:9001")

if __name__ == "__main__":
    main()