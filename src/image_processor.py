"""
Image processor for vehicle detection.
"""
import os
import cv2
import numpy as np
from typing import List, Tuple, Dict, Any, Optional
import json
from datetime import datetime
import logging

from models.detector import Vehicledetector
from config import Config


class ImageProcessor:
    """
    Processor for image analysis with vehicle detection.
    """
    
    def __init__(self):
        """Initialize the image processor."""
        self.detector = Vehicledetector()
        self.logger = logging.getLogger(__name__)
        
        # Colors for different vehicle classes
        self.colors = {
            2: (0, 255, 0),    # car - green
            3: (255, 0, 0),    # motorcycle - blue
            5: (0, 0, 255),    # bus - red
            7: (255, 255, 0)   # truck - cyan
        }
    
    def process_image(self, image_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Process an image to detect vehicles.
        
        Args:
            image_path: Path to the input image
            output_path: Path to save the annotated image (optional)
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            self.logger.info(f"Processing image: {image_path}")
            self.logger.info(f"Image dimensions: {image.shape}")
            
            # Perform detection
            detections = self.detector.detect_vehicles(image)
            
            # Create annotated image
            annotated_image = self._draw_detections(image.copy(), detections)
            
            # Save annotated image if specified
            if output_path:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                cv2.imwrite(output_path, annotated_image)
                self.logger.info(f"Annotated image saved to: {output_path}")
            
            # Generate statistics
            stats = self._generate_statistics(detections)
            
            # Prepare results
            results = {
                "input_path": image_path,
                "output_path": output_path,
                "timestamp": datetime.now().isoformat(),
                "image_dimensions": {
                    "width": image.shape[1],
                    "height": image.shape[0],
                    "channels": image.shape[2]
                },
                "detections": self._format_detections(detections),
                "statistics": stats,
                "annotated_image": annotated_image,
                "original_image": image
            }
            
            self.logger.info(f"Processing completed: {len(detections)} vehicles detected")
            return results
            
        except Exception as e:
            self.logger.error(f"Error processing image: {e}")
            raise
    
    def _draw_detections(self, image: np.ndarray, detections: List[Tuple]) -> np.ndarray:
        """
        Draw bounding boxes and labels on detections.
        
        Args:
            image: Original image
            detections: List of detections
            
        Returns:
            Image with annotations
        """
        for i, (bbox, confidence, class_id) in enumerate(detections):
            x, y, w, h = bbox
            x1, y1 = int(x), int(y)
            x2, y2 = int(x + w), int(y + h)
            
            # Color based on class
            color = self.colors.get(class_id, (128, 128, 128))
            
            # Draw bounding box
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label
            vehicle_type = Config.VEHICLE_classS.get(class_id, "unknown")
            label = f"{vehicle_type}: {confidence:.2f}"
            
            # Calculate text size
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            thickness = 2
            (text_width, text_height), baseline = cv2.getTextSize(
                label, font, font_scale, thickness
            )
            
            # Draw text background
            cv2.rectangle(
                image,
                (x1, y1 - text_height - baseline - 5),
                (x1 + text_width, y1),
                color,
                -1
            )
            
            # Draw text
            cv2.putText(
                image,
                label,
                (x1, y1 - baseline - 5),
                font,
                font_scale,
                (255, 255, 255),
                thickness
            )
            
            # Add detection number
            cv2.circle(image, (x1 + 10, y1 + 10), 15, color, -1)
            cv2.putText(
                image,
                str(i + 1),
                (x1 + 5, y1 + 15),
                font,
                0.5,
                (255, 255, 255),
                2
            )
        
        return image
    
    def _format_detections(self, detections: List[Tuple]) -> List[Dict]:
        """
        Format detections for JSON.
        
        Args:
            detections: List of detections
            
        Returns:
            List of formatted detections
        """
        formatted = []
        
        for i, (bbox, confidence, class_id) in enumerate(detections):
            formatted.append({
                "id": int(i + 1),
                "bbox": {
                    "x": float(bbox[0]),
                    "y": float(bbox[1]),
                    "width": float(bbox[2]),
                    "height": float(bbox[3])
                },
                "confidence": float(confidence),
                "class_id": int(class_id),
                "vehicle_type": Config.VEHICLE_classS.get(int(class_id), "unknown")
            })
        
        return formatted
    
    def _generate_statistics(self, detections: List[Tuple]) -> Dict[str, Any]:
        """
        Generate statistics from detections.
        
        Args:
            detections: List of detections
            
        Returns:
            Dictionary with statistics
        """
        # Count by vehicle type
        vehicle_counts: Dict[str, int] = {}
        confidence_sum = 0.0  # Use float from start
        
        for bbox, confidence, class_id in detections:
            vehicle_type = Config.VEHICLE_classS.get(class_id, "unknown")
            vehicle_counts[vehicle_type] = vehicle_counts.get(vehicle_type, 0) + 1
            confidence_sum += float(confidence)  # Convert to Python float
        
        # Calculate statistics
        total_vehicles = len(detections)
        avg_confidence = confidence_sum / total_vehicles if total_vehicles > 0 else 0
        
        return {
            "total_vehicles": int(total_vehicles),  # Ensure Python int
            "vehicle_counts": vehicle_counts,
            "average_confidence": float(round(avg_confidence, 3)),  # Ensure Python float
            "confidence_distribution": [float(det[1]) for det in detections]
        }
    
    def save_results(self, results: Dict[str, Any], output_dir: str) -> str:
        """
        Save results to JSON file.
        
        Args:
            results: Processing results
            output_dir: Output directory
            
        Returns:
            Path to saved JSON file
        """
        # Create copy of results without images (for JSON)
        json_results = results.copy()
        json_results.pop('annotated_image', None)
        json_results.pop('original_image', None)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"image_analysis_{timestamp}.json"
        json_path = os.path.join(output_dir, json_filename)
        
        # Save JSON
        os.makedirs(output_dir, exist_ok=True)
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_results, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Results saved to: {json_path}")
        return json_path


def process_image_file(image_path: str, output_dir: Optional[str] = None) -> Dict[str, Any]:
    """
    Utility function to process an image.
    
    Args:
        image_path: Path to the image
        output_dir: Output directory (optional)
        
    Returns:
        Processing results
    """
    if output_dir is None:
        output_dir = Config.OUTPUT_DIR
    
    # Generate output filename
    filename = os.path.splitext(os.path.basename(image_path))[0]
    output_path = os.path.join(output_dir, f"{filename}_annotated.jpg")
    
    # Process image
    processor = ImageProcessor()
    results = processor.process_image(image_path, output_path)
    
    # Save JSON results
    processor.save_results(results, output_dir)
    
    return results
