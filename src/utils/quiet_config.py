"""
Utility to configure environment and reduce warnings.
"""
import os
import warnings
import logging
import cv2


def setup_quiet_environment():
    """
    Configures environment to reduce warnings and noise in terminal.
    """
    # Suppress Python warnings
    warnings.filterwarnings("ignore")
    
    # Configure environment variables
    os.environ.update({
        'PYTHONWARNINGS': 'ignore',
        'OPENCV_LOG_LEVEL': 'ERROR',
        'FFMPEG_LOG_LEVEL': 'ERROR',
        'AV_LOG_QUIET': '1',
        'CUDA_VISIBLE_DEVICES': '-1',  # Disable CUDA if not needed
    })
    
    # Configure logging
    loggers_to_quiet = [
        'libav', 'ffmpeg', 'opencv', 'ultralytics', 
        'torch', 'torchvision', 'matplotlib'
    ]
    
    for logger_name in loggers_to_quiet:
        logging.getLogger(logger_name).setLevel(logging.ERROR)

    # Configure OpenCV to reduce warnings
    try:
        cv2.setLogLevel(0)  # Disable OpenCV logs
    except Exception:
        pass


def configure_streamlit_quiet():
    """
    Specific configurations for Streamlit.
    """
    # Configure for optimized headless mode
    os.environ.update({
        'STREAMLIT_SERVER_HEADLESS': 'true',
        'STREAMLIT_SERVER_ENABLE_CORS': 'false',
        'STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION': 'false',
        'STREAMLIT_LOGGER_LEVEL': 'warning'
    })


# Apply configurations automatically when imported
setup_quiet_environment()
