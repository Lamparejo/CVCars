#!/usr/bin/env python3
"""
Test script to verify all dependencies are working.
"""
import sys
import os

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

def test_imports():
    """Tests all necessary imports."""
    print("Testing imports...")
    
    try:
        print("  • OpenCV...", end=" ")
        import cv2
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • NumPy...", end=" ")
        import numpy
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • PyTorch...", end=" ")
        import torch
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • Ultralytics YOLO...", end=" ")
        from ultralytics import YOLO
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • DeepSORT...", end=" ")
        from deep_sort_realtime.deepsort_tracker import DeepSort
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • Streamlit...", end=" ")
        import streamlit
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • Plotly...", end=" ")
        import plotly
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("  • Pandas...", end=" ")
        import pandas
        print("✅")
    except ImportError as e:
        print(f"❌ {e}")
        return False
    
    return True

def test_yolo_model():
    """Tests if it can load a YOLO model."""
    print("\nTesting YOLO model...")
    
    try:
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')  # Will download automatically
        print("✅ YOLO model loaded successfully!")
        return True
    except Exception as e:
        print(f"❌ Error loading YOLO model: {e}")
        return False

def test_deepsort():
    """Tests if it can initialize DeepSORT."""
    print("\nTesting DeepSORT...")
    
    try:
        from deep_sort_realtime.deepsort_tracker import DeepSort
        tracker = DeepSort(max_age=30)
        print("✅ DeepSORT initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ Error initializing DeepSORT: {e}")
        return False

def create_test_directories():
    """Creates necessary directories."""
    print("\nCreating directories...")
    
    directories = [
        'data/input',
        'data/output', 
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ {directory}")

def main():
    """Main test function."""
    print("=" * 60)
    print("Traffic Analysis System Test")
    print("=" * 60)
    
    # Import tests
    if not test_imports():
        print("\n❌ Some imports failed. Install dependencies:")
        print("pip install -r requirements.txt")
        return False
    
    # Create directories
    create_test_directories()
    
    # YOLO test
    if not test_yolo_model():
        return False
    
    # DeepSORT test
    if not test_deepsort():
        return False
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("System ready for use!")
    print("=" * 60)
    
    print("\nNext steps:")
    print("1. Place an MP4 video in data/input/")
    print("2. Run: python run_dashboard.py")
    print("3. Or run: python run_cli.py data/input/your_video.mp4")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
