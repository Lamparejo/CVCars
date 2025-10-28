"""
Utility functions for the vehicle tracking system.
"""
import logging
import os
from datetime import datetime
from typing import List, Tuple, Optional
import cv2
import numpy as np

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config


def setup_logging(log_file: Optional[str] = None) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        log_file: Optional log file path. If None, creates timestamped log file.
        
    Returns:
        Configured logger instance.
    """
    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(Config.logs_DIR, f"vehicle_tracking_{timestamp}.log")
    
    # Ensure logs directory exists
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, Config.log_LEVEL),
        format=Config.log_FORMAT,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


def calculate_centroid(bbox: List[float]) -> Tuple[int, int]:
    """
    Calculate the centroid of a bounding box.
    
    Args:
        bbox: Bounding box in format [left, top, width, height].
        
    Returns:
        Tuple of (x, y) coordinates of the centroid.
    """
    left, top, width, height = bbox
    center_x = int(left + width / 2)
    center_y = int(top + height / 2)
    return center_x, center_y


def line_intersection(point1: Tuple[int, int], point2: Tuple[int, int], 
                     line_start: Tuple[int, int], line_end: Tuple[int, int]) -> bool:
    """
    Check if a line segment (point1 to point2) intersects with another line segment.
    
    Args:
        point1: Start point of the first line segment.
        point2: End point of the first line segment.
        line_start: Start point of the second line segment.
        line_end: End point of the second line segment.
        
    Returns:
        True if the line segments intersect, False otherwise.
    """
    def ccw(A, B, C):
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
    
    return ccw(point1, line_start, line_end) != ccw(point2, line_start, line_end) and \
           ccw(point1, point2, line_start) != ccw(point1, point2, line_end)


def draw_counting_line(frame: np.ndarray, line_start: Tuple[int, int], 
                      line_end: Tuple[int, int], count: int) -> np.ndarray:
    """
    Draw a counting line on the frame with the current count.
    
    Args:
        frame: Input frame.
        line_start: Start coordinates of the line.
        line_end: End coordinates of the line.
        count: Current vehicle count.
        
    Returns:
        frame with the counting line drawn.
    """
    # Draw the line
    cv2.line(frame, line_start, line_end, Config.LINE_COLOR, Config.LINE_THICKNESS)
    
    # Draw the count text
    text = f"Count: {count}"
    text_size = cv2.getTextSize(text, Config.FONT, Config.FONT_SCALE, Config.FONT_THICKNESS)[0]
    text_x = line_start[0]
    text_y = line_start[1] - 10 if line_start[1] > 30 else line_start[1] + 30
    
    # Draw background rectangle for text
    cv2.rectangle(frame, 
                 (text_x, text_y - text_size[1] - 5),
                 (text_x + text_size[0] + 5, text_y + 5),
                 (0, 0, 0), -1)
    
    # Draw text
    cv2.putText(frame, text, (text_x, text_y), Config.FONT, 
                Config.FONT_SCALE, (255, 255, 255), Config.FONT_THICKNESS)
    
    return frame


def draw_bounding_box(frame: np.ndarray, bbox: List[float], track_id: int, 
                     vehicle_class: str, confidence: float) -> np.ndarray:
    """
    Draw bounding box with track ID and vehicle class on the frame.
    
    Args:
        frame: Input frame.
        bbox: Bounding box in format [left, top, width, height].
        track_id: Unique track identifier.
        vehicle_class: Detected vehicle class.
        confidence: Detection confidence score.
        
    Returns:
        frame with bounding box drawn.
    """
    left, top, width, height = map(int, bbox)
    right = left + width
    bottom = top + height
    
    # Draw bounding box
    cv2.rectangle(frame, (left, top), (right, bottom), Config.BBOX_COLOR, 2)
    
    # Prepare label text - ensure no None values
    safe_vehicle_class = vehicle_class if vehicle_class is not None else "unknown"
    safe_confidence = confidence if confidence is not None else 0.0
    label = f"ID:{track_id} {safe_vehicle_class} {safe_confidence:.2f}"
    label_size = cv2.getTextSize(label, Config.FONT, Config.FONT_SCALE, Config.FONT_THICKNESS)[0]
    
    # Draw label background
    cv2.rectangle(frame,
                 (left, top - label_size[1] - 10),
                 (left + label_size[0], top),
                 Config.BBOX_COLOR, -1)
    
    # Draw label text
    cv2.putText(frame, label, (left, top - 5), Config.FONT,
                Config.FONT_SCALE, (0, 0, 0), Config.FONT_THICKNESS)
    
    return frame


def format_time(seconds: float) -> str:
    """
    Format time in seconds to HH:MM:SS format.
    
    Args:
        seconds: Time in seconds.
        
    Returns:
        Formatted time string.
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    seconds = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def validate_video_file(file_path: str) -> bool:
    """
    Validate if the file is a valid video file.
    
    Args:
        file_path: Path to the video file.
        
    Returns:
        True if valid video file, False otherwise.
    """
    if not os.path.exists(file_path):
        return False
    
    # Try to open the video file
    cap = cv2.VideoCapture(file_path)
    is_valid = cap.isOpened()
    cap.release()
    
    return is_valid


def get_video_Info(file_path: str) -> dict:
    """
    Get video file Information.
    
    Args:
        file_path: Path to the video file.
        
    Returns:
        Dictionary containing video Information.
    """
    cap = cv2.VideoCapture(file_path)
    
    if not cap.isOpened():
        return {}
    
    Info = {
        'fps': cap.get(cv2.CAP_PROP_FPS),
        'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'duration': cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
    }
    
    cap.release()
    return Info
