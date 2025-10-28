#!/usr/bin/env python3
"""
Direct image processing test for dashboard.
"""
import os
import sys
import shutil

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

def test_dashboard_with_image():
    """Copy test image to temp folder and simulate upload."""
    print("Setting up dashboard test...")
    
    # Paths
    source_image = "data/input/carro.png"
    temp_dir = "data/temp"
    target_image = os.path.join(temp_dir, "carro_test.png")
    
    # Check if source image exists
    if not os.path.exists(source_image):
        print(f"❌ Source image not found: {source_image}")
        return False
    
    # Create temp directory if it doesn't exist
    os.makedirs(temp_dir, exist_ok=True)
    
    # Copy image
    try:
        shutil.copy2(source_image, target_image)
        print(f"✅ Image copied to: {target_image}")
        
        # Check if it was copied correctly
        if os.path.exists(target_image):
            size = os.path.getsize(target_image)
            print(f"File size: {size} bytes")
            return True
        else:
            print("❌ Failed to copy file")
            return False
            
    except Exception as e:
        print(f"❌ Error copying file: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("DASHBOARD PREPARATION TEST")
    print("=" * 50)
    
    success = test_dashboard_with_image()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ PREPARATION COMPLETED!")
        print("Now you can test upload in dashboard")
        print("Access: http://localhost:8501")
    else:
        print("❌ Preparation failed")
    print("=" * 50)
