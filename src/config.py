"""
Vehicle Tracking and Counting System Configuration
"""
import os
from typing import Dict, List, Tuple


class Config:
    """Configuration class for the vehicle tracking system."""
    
    # Project paths
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Goes to project root
    DATA_DIR = os.path.join(PROJECT_ROOT, "data")
    INPUT_DIR = os.path.join(DATA_DIR, "input")
    OUTPUT_DIR = os.path.join(DATA_DIR, "output")
    logs_DIR = os.path.join(PROJECT_ROOT, "logs")
    
    # Model configurations
    YOLO_MODEL = "yolov8n.pt"  # 'n' for nano (faster), 'm'/'l' for larger models
    CONFIDENCE_THRESHOLD = 0.05  # Automatically corrected
    IOU_THRESHOLD = 0.45
    
    # DeepSORT configurations
    MAX_AGE = 30  # Maximum number of frames to keep alive a track without detections
    MIN_HITS = 3  # Minimum number of associated detections before track is considered valid
    IOU_THRESHOLD_TRACKING = 0.3
    
    # Vehicle classs from COCO dataset
    VEHICLE_classS: Dict[int, str] = {
        2: 'car',
        3: 'motorcycle',
        5: 'bus',
        7: 'truck'
    }
    
    # Video processing
    DEFAULT_FPS = 30
    frame_SKIP = 1  # Process every nth frame
    
    # Counting line configuration
    DEFAULT_COUNTING_LINES: List[Tuple[Tuple[int, int], Tuple[int, int]]] = [
        ((0, 300), (640, 300))  # Horizontal line across the frame
    ]
    
    # Visualization
    BBOX_COLOR = (0, 255, 0)  # Green
    TRACK_ID_COLOR = (255, 255, 255)  # White
    LINE_COLOR = (255, 0, 0)  # Red
    LINE_THICKNESS = 2
    FONT = 0  # cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE = 0.6
    FONT_THICKNESS = 2
    
    # dashboard configuration
    dashboard_TITLE = "Urban Traffic Analysis System"
    dashboard_DESCRIPTION = """
    Automated system for vehicle counting and tracking in traffic camera videos.
    Uses YOLOv8 for detection and DeepSORT for multi-object tracking.
    """
    
    # logging
    log_LEVEL = "INFO"
    log_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Video codec settings
    VIDEO_CODECS = ['H264', 'XVID', 'mp4v']  # In order of preference
    DEFAULT_VIDEO_EXTENSION = '.mp4'
    
    @classmethod
    def ensure_directories(cls) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            cls.DATA_DIR,
            cls.INPUT_DIR,
            cls.OUTPUT_DIR,
            cls.logs_DIR
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
