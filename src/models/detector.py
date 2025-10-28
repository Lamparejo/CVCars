"""
Vehicle detection model using YOLOv8.
"""
import logging
from typing import List, Tuple
import numpy as np
from ultralytics import YOLO

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config


class Vehicledetector:
    """
    Vehicle detection class using YOLOv8 model.
    """
    
    def __init__(self, model_path: str = Config.YOLO_MODEL, 
                 confidence_threshold: float = Config.CONFIDENCE_THRESHOLD):
        """
        Initialize the vehicle detector.
        
        Args:
            model_path: Path to the YOLO model file.
            confidence_threshold: Minimum confidence threshold for detections.
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.model = None
        self.logger = logging.getLogger(__name__)
        
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the YOLO model."""
        try:
            self.model = YOLO(self.model_path)
            self.logger.info(f"Successfully loaded YOLO model: {self.model_path}")
        except Exception as e:
            self.logger.error(f"Failed to load YOLO model: {e}")
            raise
    
    def detect_vehicles(self, frame: np.ndarray) -> List[Tuple[List[float], float, int]]:
        """
        Detect vehicles in a frame.
        
        Args:
            frame: Input frame for vehicle detection.
            
        Returns:
            List of detections in format: ([left, top, width, height], confidence, class_id)
        """
        if self.model is None:
            self.logger.error("Model not loaded")
            return []
        
        try:
            # Run inference
            results = self.model(frame, verbose=False)
            
            detections = []
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes:
                        # Extract box coordinates and confidence
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # Filter for vehicle classs and confidence threshold
                        if (class_id in Config.VEHICLE_classS and 
                            confidence >= self.confidence_threshold):
                            
                            # Convert to [left, top, width, height] format
                            bbox = [x1, y1, x2 - x1, y2 - y1]
                            detections.append((bbox, confidence, class_id))
            
            return detections
            
        except Exception as e:
            self.logger.error(f"Error during vehicle detection: {e}")
            return []
    
    def get_vehicle_class_name(self, class_id: int) -> str:
        """
        Get vehicle class name from class ID.
        
        Args:
            class_id: COCO class ID.
            
        Returns:
            Vehicle class name.
        """
        return Config.VEHICLE_classS.get(class_id, "unknown")
    
    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess frame before detection (if needed).
        
        Args:
            frame: Input frame.
            
        Returns:
            Preprocessed frame.
        """
        # Currently no preprocessing needed for YOLO
        # This method can be extended for future enhancements
        return frame
    
    def __del__(self):
        """Cleanup resources."""
        if self.model is not None:
            del self.model
