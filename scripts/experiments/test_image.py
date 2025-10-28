#!/usr/bin/env python3
"""
Simple image processing test.
"""
import os
import sys
import cv2

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

def test_image_processing():
    """Simple image processing test."""
    from image_processor import ImageProcessor
    
    print("Testing image processing...")
    
    image_path = "data/input/carro.png"
    output_path = "data/output/carro_annotated.jpg"
    
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    try:
        print(f"Loading image: {image_path}")
        image = cv2.imread(image_path)
        
        if image is None:
            print("❌ Error loading image")
            return
        
        print(f"✅ Image loaded: {image.shape}")
        
        print("Creating processor...")
        processor = ImageProcessor()
        
        print("Processing image...")
        results = processor.process_image(image_path, output_path)
        
        print("Results:")
        print(f"   • Total vehicles: {results['statistics']['total_vehicles']}")
        print(f"   • Average confidence: {results['statistics']['average_confidence']:.1%}")
        print(f"   • Types detected: {list(results['statistics']['vehicle_counts'].keys())}")
        
        for i, det in enumerate(results['detections']):
            print(f"   • Detection {i+1}: {det['vehicle_type']} ({det['confidence']:.1%})")
        
        if os.path.exists(output_path):
            print(f"✅ Annotated image saved at: {output_path}")
        
        print("Processing completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_image_processing()
