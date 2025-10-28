#!/usr/bin/env python3
"""
Final quick detection test.
"""
import os
import sys
import cv2

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

from src.models.detector import Vehicledetector
from src.config import Config

def quick_test():
    """Quick detection test."""
    print("Quick detection test...")
    
    # Check configuration
    print(f"Current configuration:")
    print(f"   • Model: {Config.YOLO_MODEL}")
    print(f"   • Threshold: {Config.CONFIDENCE_THRESHOLD}")
    print(f"   • Input dir: {Config.INPUT_DIR}")
    
    # Check if image exists
    image_path = os.path.join(Config.INPUT_DIR, "carro.png")
    
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return False
    
    print(f"✅ Image found: {image_path}")
    
    try:
        # Load image
        image = cv2.imread(image_path)
        
        if image is None:
            print("❌ Error loading image")
            return False
        
        print(f"✅ Image loaded: {image.shape}")
        
        # Create detector
        detector = Vehicledetector()
        print("✅ Detector created")
        
        # Make detections
        detections = detector.detect_vehicles(image)
        print(f"Detections found: {len(detections)}")
        
        # Show detections
        for i, (bbox, confidence, class_id) in enumerate(detections):
            vehicle_type = Config.VEHICLE_CLASSES.get(class_id, "unknown")
            print(f"   • {i+1}: {vehicle_type} (confidence: {confidence:.3f})")
        
        if len(detections) > 0:
            print("✅ DETECTION WORKING!")
            return True
        else:
            print("⚠️  No detections (may be normal if no vehicles)")
            return False
            
    except Exception as e:
        print(f"❌ Error during test: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("FINAL QUICK TEST")
    print("=" * 50)
    
    success = quick_test()
    
    print("\n" + "=" * 50)
    if success:
        print("SYSTEM WORKING PERFECTLY!")
        print("Ready to use with real videos!")
    else:
        print("⚠️  Check configurations")
    print("=" * 50)
