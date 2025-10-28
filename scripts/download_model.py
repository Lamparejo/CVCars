#!/usr/bin/env python3
"""
Script to download YOLO models correctly.
"""

import os
import sys
from pathlib import Path

def download_yolo_model():
    """Downloads the YOLO model using the ultralytics library."""
    print("Downloading YOLOv8 model...")
    
    try:
        # Import ultralytics for automatic download
        from ultralytics import YOLO
        
        # Create models directory if it doesn't exist
        models_dir = Path("models")
        models_dir.mkdir(exist_ok=True)
        
        # YOLO downloads automatically when instantiated
        print("Starting YOLOv8n download...")
        model = YOLO('yolov8n.pt')
        
        # Check if the model was downloaded correctly
        model_path = Path("yolov8n.pt")
        if model_path.exists():
            # Move to the models folder
            import shutil
            shutil.move("yolov8n.pt", "models/yolov8n.pt")
            print("YOLOv8n model downloaded successfully!")
            return True
        else:
            print("Error: Model was not downloaded correctly")
            return False
            
    except ImportError:
        print("Error: ultralytics is not installed")
        print("Run: pip install ultralytics")
        return False
    except Exception as e:
        print(f"Error: Failed to download model: {e}")
        return False

def verify_model():
    """Checks if the model is working."""
    print("Verifying model...")
    
    try:
        from ultralytics import YOLO
        
        model_path = "models/yolov8n.pt"
        if not os.path.exists(model_path):
            print("Error: Model not found")
            return False
        
        # Try to load the model
        model = YOLO(model_path)
        print("Model loaded successfully!")
        
        # Model information
        print(f"File: {model_path}")
        print(f"Size: {os.path.getsize(model_path) / 1024 / 1024:.1f} MB")
        
        return True
        
    except Exception as e:
        print(f"Error: Failed to verify model: {e}")
        return False

def main():
    """Main function."""
    print("YOLO Model Download System")
    print("=" * 40)
    
    # Check if a valid model already exists
    if os.path.exists("models/yolov8n.pt"):
        print("Existing model found, verifying...")
        if verify_model():
            print("Valid model! No need to download again.")
            return
        else:
            print("Corrupted model, removing and downloading again...")
            os.remove("models/yolov8n.pt")
    
    # Download model
    success = download_yolo_model()
    
    if success:
        # Check if it works
        if verify_model():
            print("\nSuccess: Model ready for use!")
        else:
            print("\nError: Model downloaded but not working")
            sys.exit(1)
    else:
        print("\nError: Failed to download model")
        sys.exit(1)

if __name__ == "__main__":
    main()
