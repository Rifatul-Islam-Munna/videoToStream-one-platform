#!/usr/bin/env python3

import requests
import io
import json

def create_minimal_mp4():
    """Create a minimal valid MP4 file for testing"""
    # This is a minimal MP4 header - just enough to pass basic validation
    # In reality, you'd want a real video file
    mp4_header = bytes([
        # ftyp box
        0x00, 0x00, 0x00, 0x20,  # Box size
        0x66, 0x74, 0x79, 0x70,  # Box type 'ftyp'
        0x69, 0x73, 0x6F, 0x6D,  # Major brand 'isom'
        0x00, 0x00, 0x02, 0x00,  # Minor version
        0x69, 0x73, 0x6F, 0x6D,  # Compatible brand 'isom'
        0x69, 0x73, 0x6F, 0x32,  # Compatible brand 'iso2'
        0x61, 0x76, 0x63, 0x31,  # Compatible brand 'avc1'
        0x6D, 0x70, 0x34, 0x31,  # Compatible brand 'mp41'
    ])
    
    # Add some dummy data to make it larger
    dummy_data = b'\x00' * (1024 * 100)  # 100KB of dummy data
    
    return mp4_header + dummy_data

def test_upload_and_url_generation():
    """Test upload and check URL generation"""
    
    # Create test video data
    video_data = create_minimal_mp4()
    
    # Prepare file for upload
    files = {
        'file': ('test_video.mp4', io.BytesIO(video_data), 'video/mp4')
    }
    
    print("Testing upload to video API...")
    
    try:
        # Upload the file
        response = requests.post('http://localhost:8000/upload', files=files)
        
        print(f"Upload response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("Upload successful!")
            print("\nResponse details:")
            print(json.dumps(result, indent=2))
            
            # Check URLs
            streaming_url = result.get('streaming_url', '')
            minio_url = result.get('minio_url', '')
            
            print(f"\nStreaming URL: {streaming_url}")
            print(f"MinIO URL: {minio_url}")
            
            # Analyze MinIO URL
            if 'localhost:9000' in minio_url:
                print("✅ SUCCESS: MinIO URL uses external endpoint (localhost:9000)")
            elif 'minio:9000' in minio_url:
                print("❌ ISSUE: MinIO URL still uses internal endpoint (minio:9000)")
            else:
                print(f"⚠️  UNEXPECTED: URL format: {minio_url}")
                
            # Test streaming endpoint
            if streaming_url.startswith('/stream/'):
                full_stream_url = f"http://localhost:8000{streaming_url}"
                print(f"\nTesting streaming endpoint: {full_stream_url}")
                
                try:
                    # Test basic access
                    stream_response = requests.head(full_stream_url)
                    print(f"Streaming endpoint HEAD response: {stream_response.status_code}")
                    
                    if stream_response.status_code == 200:
                        print("✅ Streaming endpoint accessible")
                        # Check for range support
                        if 'accept-ranges' in stream_response.headers:
                            print("✅ Range requests supported")
                    else:
                        print(f"⚠️  Streaming endpoint issue: {stream_response.status_code}")
                        
                except Exception as e:
                    print(f"❌ Error testing streaming endpoint: {e}")
            
            return result
        else:
            print(f"Upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"Error during upload: {e}")
        return None

def test_video_list():
    """Test video list endpoint"""
    print("\n" + "="*50)
    print("Testing video list endpoint...")
    
    try:
        response = requests.get('http://localhost:8000/videos')
        print(f"Video list response: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Total videos: {result.get('count', 0)}")
            
            videos = result.get('videos', [])
            for video in videos:
                print(f"\nVideo: {video.get('original_name', 'Unknown')}")
                print(f"  Streaming URL: {video.get('streaming_url', '')}")
                print(f"  MinIO URL: {video.get('minio_url', '')}")
        else:
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"Error getting video list: {e}")

if __name__ == "__main__":
    print("🎥 Testing Video Streamer URL Generation")
    print("="*50)
    
    # Test upload and URL generation
    upload_result = test_upload_and_url_generation()
    
    # Test video list
    test_video_list()
    
    print("\n" + "="*50)
    print("Summary:")
    print("- Main issue: URLs using internal Docker hostname 'minio:9000'")
    print("- Fix applied: Added MINIO_EXTERNAL_ENDPOINT environment variable")
    print("- New behavior: URLs should use 'localhost:9000' for browser access")
    print("- Additional: Added /stream/ endpoint for proper video streaming")