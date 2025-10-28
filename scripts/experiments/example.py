"""
Simple example of using the vehicle tracking system.
"""
import os
import sys

# Add src to path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

def example_usage():
    """Example of basic system usage."""
    print("=" * 60)
    print("Urban Traffic Analysis System")
    print("=" * 60)
    
    print("\nThis system offers the following features:")
    print("   • Automatic vehicle detection using YOLOv8")
    print("   • Multi-object tracking with DeepSORT")
    print("   • Vehicle counting through virtual lines")
    print("   • Interactive web dashboard with Streamlit")
    print("   • Detailed analysis and visualizations")
    
    print("\nHow to use:")
    print("   1. CLI: python run_cli.py data/input/your_video.mp4")
    print("   2. Dashboard: python run_dashboard.py")
    print("   3. Test system: python test_system.py")
    
    print("\nVehicle types detected:")
    print("   • Cars")
    print("   • Motorcycles") 
    print("   • Buses")
    print("   • Trucks")
    
    print("\nAvailable models:")
    print("   • yolov8n.pt - Fast (recommended for starting)")
    print("   • yolov8s.pt - Balanced")
    print("   • yolov8m.pt - Accurate")
    print("   • yolov8l.pt - Very accurate")
    
    print("\nFile structure:")
    print("   • data/input/  - Place your videos here")
    print("   • data/output/ - Processed videos are saved here")
    print("   • logs/        - System logs")
    
    print("\nTo access the web dashboard:")
    print("   1. Run: python run_dashboard.py")
    print("   2. Open: http://localhost:8501")
    print("   3. Upload your video")
    print("   4. Configure the parameters")
    print("   5. Click 'Process Video'")
    
    print("\nImportant tips:")
    print("   • Use good quality videos for better results")
    print("   • Position counting lines perpendicular to traffic")
    print("   • Adjust confidence threshold as needed")
    print("   • Monitor logs for troubleshooting")
    
    print("\nIMPORTANT - Optimized Detection:")
    print("   • System configured with confidence threshold 0.05")
    print("   • Use videos with clearly visible vehicles")
    print("   • Avoid very dark or low-resolution videos")
    print("   • Works best with normal moving traffic")
    
    print("\nTest with available real images:")
    print("   • data/input/bus.jpg - Image with bus (for testing)")
    print("   • Place your own videos in data/input/")
    
    print("\nIf still not detecting vehicles:")
    print("   1. Lower the threshold further: CONFIDENCE_THRESHOLD = 0.01")
    print("   2. Use larger model: YOLO_MODEL = 'yolov8s.pt'")
    print("   3. Check input video quality")
    print("   4. Run: python debug_detection.py")
    
    print("\nSystem requirements:")
    print("   • Python 3.10+")
    print("   • 8GB RAM minimum (16GB recommended)")
    print("   • CUDA GPU optional (accelerates processing)")
    
    print("\n" + "=" * 60)
    print("System ready for use!")
    print("=" * 60)

if __name__ == "__main__":
    example_usage()
