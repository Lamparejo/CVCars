#!/usr/bin/env python3
"""
Specific test for automatic reprocessing.
"""
import time

def test_reprocessing_logic():
    """Simulate change detection logic."""
    print("Testing reprocessing logic...")
    
    # Simulate configurations
    prev_config = {
        'model_path': 'yolov8n.pt',
        'confidence_threshold': 0.05,
        'counting_lines': None
    }
    
    current_config = {
        'model_path': 'yolov8n.pt',
        'confidence_threshold': 0.3,  # Change here
        'counting_lines': None
    }
    
    # Simulate change detection
    relevant_keys = ['model_path', 'confidence_threshold', 'counting_lines']
    
    changed_keys = []
    for key in relevant_keys:
        old_val = prev_config.get(key)
        new_val = current_config.get(key)
        
        # For numeric values, check significant difference
        if key == 'confidence_threshold':
            if old_val is not None and new_val is not None:
                if abs(float(old_val) - float(new_val)) > 0.001:  # Minimum difference
                    changed_keys.append(f"{key}: {old_val:.3f} → {new_val:.3f}")
        else:
            if old_val != new_val:
                changed_keys.append(f"{key}: {old_val} → {new_val}")
    
    print(f"Previous configuration: {prev_config}")
    print(f"Current configuration: {current_config}")
    
    if changed_keys:
        print(f"✅ Changes detected: {', '.join(changed_keys)}")
        return True
    else:
        print("❌ No changes detected")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("REPROCESSING LOGIC TEST")
    print("=" * 60)
    
    success = test_reprocessing_logic()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ DETECTION LOGIC WORKING!")
        print("Instructions for dashboard test:")
        print("   1. Load an image using the test button")
        print("   2. Process the image")
        print("   3. Change the confidence threshold")
        print("   4. Observe messages in the sidebar")
    else:
        print("❌ Problem in detection logic")
    print("=" * 60)
