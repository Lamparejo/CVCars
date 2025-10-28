#!/usr/bin/env python3
"""
Script to run processing via command line.
"""
import sys
import os
import subprocess

def main():
    """Runs processing via CLI."""
    if len(sys.argv) < 2:
        print("Traffic Analysis System - CLI")
        print("=" * 50)
        print("Usage: python run_cli.py <video_file> [options]")
        print("\nExamples:")
        print("  python run_cli.py data/input/video.mp4")
        print("  python run_cli.py data/input/video.mp4 -o data/output/processed.mp4")
        print("  python run_cli.py data/input/video.mp4 --display")
        print("\nOptions:")
        print("  -o, --output    Output file")
        print("  -m, --model     YOLO model (yolov8n.pt, yolov8s.pt, etc.)")
        print("  -c, --confidence Confidence threshold (0.1-1.0)")
        print("  --display       Show video during processing")
        print("  --no-save       Don't save processed video")
        print("\nTo use the web dashboard, run: python run_dashboard.py")
        sys.exit(1)
    
    # Path to the virtual environment Python
    script_dir = os.path.dirname(os.path.abspath(__file__))
    venv_python = os.path.join(script_dir, '.venv', 'bin', 'python')
    
    # Path to the main script
    main_script = os.path.join(script_dir, 'main.py')
    
    # Check if the video file exists
    video_file = sys.argv[1]
    if not os.path.exists(video_file):
        print(f"Video file not found: {video_file}")
        print("TIP: Place your videos in data/input/")
        sys.exit(1)
    
    # Command to run processing
    cmd = [venv_python, main_script] + sys.argv[1:]
    
    try:
        print(f"Processing video: {video_file}")
        print("This may take a few minutes...")
        print("-" * 50)
        
        subprocess.run(cmd, check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"Error during processing: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user")
        sys.exit(0)

if __name__ == "__main__":
    main()
