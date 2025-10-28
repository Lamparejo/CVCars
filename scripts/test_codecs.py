#!/usr/bin/env python3
"""
Script to test video codecs availability and compatibility.
"""
import cv2
import os
import tempfile
import numpy as np

def test_codec(codec_name, extension='.mp4'):
    """Test if a specific codec works for video writing."""
    try:
        # Create a test frame
        frame = np.zeros((240, 320, 3), dtype=np.uint8)
        frame[:] = (0, 255, 0)  # Green frame
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as tmp_file:
            temp_path = tmp_file.name
        
        # Try to create video writer
        fourcc = cv2.VideoWriter_fourcc(*codec_name)
        writer = cv2.VideoWriter(temp_path, fourcc, 30.0, (320, 240))
        
        if not writer.isOpened():
            os.unlink(temp_path)
            return False, "Failed to open VideoWriter"
        
        # Write a few test frames
        for i in range(10):
            writer.write(frame)
        
        writer.release()
        
        # Check if file was created and has reasonable size
        if os.path.exists(temp_path):
            file_size = os.path.getsize(temp_path)
            os.unlink(temp_path)
            
            if file_size > 1000:  # At least 1KB
                return True, f"Success - File size: {file_size} bytes"
            else:
                return False, f"File too small: {file_size} bytes"
        else:
            return False, "Output file not created"
            
    except Exception as e:
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.unlink(temp_path)
        return False, str(e)

def main():
    """Test various codecs."""
    print("Testing video codecs compatibility...")
    print("=" * 50)
    
    codecs_to_test = [
        ('H264', '.mp4'),
        ('h264', '.mp4'), 
        ('X264', '.mp4'),
        ('XVID', '.avi'),
        ('MJPG', '.avi'),
        ('mp4v', '.mp4'),
        ('MP4V', '.mp4'),
        ('DIVX', '.avi'),
        ('FMP4', '.mp4'),
        ('H265', '.mp4'),
    ]
    
    working_codecs = []
    
    for codec, ext in codecs_to_test:
        success, message = test_codec(codec, ext)
        status = "WORKING" if success else "✗ FAILED"
        print(f"{codec:8} ({ext:4}): {status:10} - {message}")
        
        if success:
            working_codecs.append((codec, ext))
    
    print("\n" + "=" * 50)
    print(f"Summary: {len(working_codecs)}/{len(codecs_to_test)} codecs working")
    
    if working_codecs:
        print("\nRecommended codecs (in order):")
        for i, (codec, ext) in enumerate(working_codecs[:3], 1):
            print(f"{i}. {codec} ({ext})")
    else:
        print("\nWARNING: No codecs are working properly!")
    
    print("\nOpenCV version:", cv2.__version__)

if __name__ == "__main__":
    main()
