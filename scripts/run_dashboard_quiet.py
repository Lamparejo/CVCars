#!/usr/bin/env python3
"""
Clean script to run the dashboard without codec warnings.
"""
import os
import sys
import warnings
import logging
import subprocess

# Suppress all codec-related warnings
warnings.filterwarnings("ignore")
os.environ['PYTHONWARNINGS'] = 'ignore'

# Configure logging to reduce noise
logging.getLogger('libav').setLevel(logging.CRITICAL)
logging.getLogger('ffmpeg').setLevel(logging.CRITICAL)
logging.getLogger('opencv').setLevel(logging.CRITICAL)
logging.getLogger('streamlit').setLevel(logging.WARNING)

# Environment variables to reduce OpenCV/FFmpeg warnings
os.environ['OPENCV_LOG_LEVEL'] = 'ERROR'
os.environ['FFMPEG_LOG_LEVEL'] = 'ERROR'
os.environ['AV_LOG_QUIET'] = '1'

def main():
    """
    Runs the Streamlit dashboard with optimized configurations.
    """
    print("Starting Traffic Analysis Dashboard...")
    print("Web interface: http://localhost:8501")
    print("Optimized configurations to reduce warnings")
    print("-" * 50)
    
    # Path to the dashboard
    dashboard_path = os.path.join(
        os.path.dirname(__file__), 
        'src', 'dashboard', 'app.py'
    )
    
    # Run Streamlit with optimized configurations
    cmd = [
        sys.executable, '-m', 'streamlit', 'run', dashboard_path,
        '--server.headless', 'true',
        '--server.enableCORS', 'false',
        '--server.enableXsrfProtection', 'false',
        '--logger.level', 'warning'
    ]
    
    try:
        # Redirect stderr to reduce warnings in terminal
        with open(os.devnull, 'w') as devnull:
            subprocess.run(
                cmd, 
                stderr=devnull if os.name != 'nt' else None,
                env={**os.environ, 'PYTHONWARNINGS': 'ignore'}
            )
    except KeyboardInterrupt:
        print("\nDashboard stopped by user")
    except Exception as e:
        print(f"Error: Failed to run dashboard: {e}")
        print("TIP: Trying to run with default configurations...")
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', dashboard_path])


if __name__ == "__main__":
    main()
