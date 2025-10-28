#!/usr/bin/env python3
"""
Simple test with official YOLO image.
"""
import os
import sys
from ultralytics import YOLO

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

# Import after path setup
try:
    from src.config import Config
except ImportError:
    # Fallback if import fails
    class Config:
        YOLO_MODEL = "yolov8n.pt"
        CONFIDENCE_THRESHOLD = 0.5
        VEHICLE_CLASSES = {0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle', 5: 'bus', 7: 'truck'}


def test_yolo_with_official_image():
    """Test with official ultralytics image."""
    print("Testing YOLO with official image...")
    
    # Load model
    model = YOLO(Config.YOLO_MODEL)
    
    # Use official YOLO image (comes with package)
    # This image is guaranteed to have detections
    test_url = "https://ultralytics.com/images/bus.jpg"
    
    print(f"Testing with: {test_url}")
    
    # Make predictions with different thresholds
    thresholds = [0.1, 0.2, 0.3, 0.4, 0.5]
    
    for threshold in thresholds:
        print(f"\nTesting with threshold {threshold}:")
        
        try:
            results = model(test_url, conf=threshold, verbose=True)
            
            total_detections = 0
            vehicle_detections = 0
            
            print("Detections found:")
            
            for result in results:
                if result.boxes is not None:
                    total_detections = len(result.boxes)
                    
                    for i, box in enumerate(result.boxes):
                        class_id = int(box.cls[0].cpu().numpy())
                        confidence = float(box.conf[0].cpu().numpy())
                        class_name = model.names[class_id]
                        
                        print(f"   • {i+1}: {class_name} (ID: {class_id}) - {confidence:.3f}")
                        
                        if class_id in Config.VEHICLE_CLASSES:
                            vehicle_detections += 1
                            print(f"     ✅ Vehicle: {Config.VEHICLE_CLASSES[class_id]}")
            
            print(f"Total: {total_detections}, vehicles: {vehicle_detections}")
            
            if vehicle_detections > 0:
                print(f"✅ Success! Found {vehicle_detections} vehicles with threshold {threshold}")
                return threshold
                
        except Exception as e:
            print(f"❌ Error with threshold {threshold}: {e}")
    
    print("❌ No vehicles detected at any threshold")
    return None


def test_all_classes():
    """Test to see all detected classes."""
    print("\nTesting all detected classes...")
    
    model = YOLO(Config.YOLO_MODEL)
    test_url = "https://ultralytics.com/images/bus.jpg"
    
    try:
        results = model(test_url, conf=0.1, verbose=False)
        
        print("All detections (threshold 0.1):")
        
        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    class_id = int(box.cls[0].cpu().numpy())
                    confidence = float(box.conf[0].cpu().numpy())
                    class_name = model.names[class_id]
                    
                    is_vehicle = "✅ Vehicle" if class_id in Config.VEHICLE_CLASSES else "❌ Not a vehicle"
                    print(f"   • {class_name} (ID: {class_id}) - {confidence:.3f} - {is_vehicle}")
        
    except Exception as e:
        print(f"❌ Error in test: {e}")


def fix_config_automatically():
    """Fixes configuration automatically."""
    print("\nFixing configuration automatically...")
    
    # Test with very low threshold
    working_threshold = test_yolo_with_official_image()
    
    if working_threshold:
        print(f"\n✅ Found working threshold: {working_threshold}")
        
        # Update config
        config_path = os.path.join(current_dir, 'src', 'config.py')
        
        try:
            with open(config_path, 'r') as f:
                content = f.read()
            
            # Replace threshold
            old_line = f"CONFIDENCE_THRESHOLD = {Config.CONFIDENCE_THRESHOLD}"
            new_line = f"CONFIDENCE_THRESHOLD = {working_threshold}"
            content = content.replace(old_line, new_line)
            
            with open(config_path, 'w') as f:
                f.write(content)
            
            print(f"✅ Configuration updated! New threshold: {working_threshold}")
            return True
            
        except Exception as e:
            print(f"❌ Error updating config: {e}")
    
    else:
        print("❌ Could not find a working threshold")
        print("Trying with larger model...")
        
        # Try larger model
        try:
            print("Downloading yolov8s.pt model...")
            model_s = YOLO('yolov8s.pt')
            
            results = model_s("https://ultralytics.com/images/bus.jpg", conf=0.2, verbose=False)
            
            vehicle_count = 0
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes:
                        class_id = int(box.cls[0].cpu().numpy())
                        if class_id in Config.VEHICLE_CLASSES:
                            vehicle_count += 1
            
            if vehicle_count > 0:
                print(f"✅ yolov8s.pt model works! ({vehicle_count} vehicles)")
                
                # Update to model S
                config_path = os.path.join(current_dir, 'src', 'config.py')
                with open(config_path, 'r') as f:
                    content = f.read()
                
                content = content.replace('YOLO_MODEL = "yolov8n.pt"', 'YOLO_MODEL = "yolov8s.pt"')
                content = content.replace(f'CONFIDENCE_THRESHOLD = {Config.CONFIDENCE_THRESHOLD}', 'CONFIDENCE_THRESHOLD = 0.2')
                
                with open(config_path, 'w') as f:
                    f.write(content)
                
                print("✅ Configuration updated to yolov8s.pt with threshold 0.2")
                return True
                
        except Exception as e:
            print(f"❌ Error with model S: {e}")
    
    return False


def main():
    """Main function."""
    print("=" * 60)
    print("Simple Detection Test")
    print("=" * 60)
    
    # Test classes
    test_all_classes()
    
    # Try to fix automatically
    if fix_config_automatically():
        print("\nPROBLEM SOLVED!")
        print("Run the system again:")
        print("   python test_system.py")
        print("   python run_dashboard.py")
    else:
        print("\nPersistent problem")
        print("Try:")
        print("   1. Check internet connection")
        print("   2. Reinstall ultralytics: pip install ultralytics --upgrade")
        print("   3. Use a video with clearly visible cars")


if __name__ == "__main__":
    main()
