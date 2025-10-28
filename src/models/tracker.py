"""
Vehicle tracking using DeepSORT algorithm.
"""
import logging
from typing import List, Tuple, Dict, Any
import numpy as np
from deep_sort_realtime.deepsort_tracker import DeepSort

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config


class VehicleTracker:
    """
    Vehicle tracking class using DeepSORT algorithm.
    """
    
    def __init__(self, max_age: int = Config.MAX_AGE, 
                 min_hits: int = Config.MIN_HITS,
                 iou_threshold: float = Config.IOU_THRESHOLD_TRACKING):
        """
        Initialize the vehicle tracker.
        
        Args:
            max_age: Maximum number of frames to keep alive a track without detections.
            min_hits: Minimum number of associated detections before track is confirmed.
            iou_threshold: IoU threshold for matching detections to tracks.
        """
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.logger = logging.getLogger(__name__)
        
        # Initialize DeepSORT tracker
        self.tracker = DeepSort(
            max_age=max_age,
            n_init=min_hits,
            max_iou_distance=iou_threshold
        )
        
        # Track management
        self.active_tracks: Dict[int, Dict[str, Any]] = {}
        self.track_history: Dict[int, List[Tuple[int, int]]] = {}
        
        self.logger.info("VehicleTracker initialized successfully")
    
    def update_tracks(self, detections: List[Tuple[List[float], float, int]], 
                     frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Update tracks with new detections.
        
        Args:
            detections: List of detections in format ([bbox], confidence, class_id).
            frame: Current frame.
            
        Returns:
            List of active tracks with their Information.
        """
        try:
            # Format detections for DeepSORT
            formatted_detections = []
            for bbox, confidence, class_id in detections:
                # Convert class_id to class name for DeepSORT
                vehicle_class = Config.VEHICLE_classS.get(class_id, 'unknown')
                # DeepSORT expects [left, top, width, height] format
                formatted_detections.append((bbox, confidence, vehicle_class))
            
            # Update tracker
            tracks = self.tracker.update_tracks(formatted_detections, frame=frame)
            
            # Process tracks
            active_tracks = []
            for track in tracks:
                if not track.is_confirmed():
                    continue
                
                # Get class information
                vehicle_class = getattr(track, 'det_class', 'unknown')
                # Convert class name back to class_id for compatibility
                class_id = None
                for cid, cname in Config.VEHICLE_classS.items():
                    if cname == vehicle_class:
                        class_id = cid
                        break
                if class_id is None:
                    class_id = 0  # Default fallback
                
                track_Info = {
                    'track_id': track.track_id,
                    'bbox': track.to_ltwh(),  # [left, top, width, height]
                    'confidence': getattr(track, 'det_conf', 0.0),
                    'class_id': class_id,
                    'vehicle_class': vehicle_class,
                    'centroid': self._calculate_centroid(track.to_ltwh())
                }
                
                # Update track history
                self._update_track_history(track.track_id, track_Info['centroid'])
                
                # Update active tracks dictionary
                self.active_tracks[track.track_id] = track_Info
                
                active_tracks.append(track_Info)
            
            return active_tracks
            
        except Exception as e:
            self.logger.error(f"Error updating tracks: {e}")
            return []
    
    def _calculate_centroid(self, bbox: List[float]) -> Tuple[int, int]:
        """
        Calculate centroid of bounding box.
        
        Args:
            bbox: Bounding box in [left, top, width, height] format.
            
        Returns:
            Centroid coordinates (x, y).
        """
        left, top, width, height = bbox
        center_x = int(left + width / 2)
        center_y = int(top + height / 2)
        return center_x, center_y
    
    def _update_track_history(self, track_id: int, centroid: Tuple[int, int]) -> None:
        """
        Update the position history for a track.
        
        Args:
            track_id: Unique track identifier.
            centroid: Current centroid position.
        """
        if track_id not in self.track_history:
            self.track_history[track_id] = []
        
        self.track_history[track_id].append(centroid)
        
        # Limit history size to prevent memory issues
        max_history_size = 100
        if len(self.track_history[track_id]) > max_history_size:
            self.track_history[track_id] = self.track_history[track_id][-max_history_size:]
    
    def get_track_history(self, track_id: int) -> List[Tuple[int, int]]:
        """
        Get position history for a specific track.
        
        Args:
            track_id: Unique track identifier.
            
        Returns:
            List of centroid positions for the track.
        """
        return self.track_history.get(track_id, [])
    
    def get_active_track_count(self) -> int:
        """
        Get the number of currently active tracks.
        
        Returns:
            Number of active tracks.
        """
        return len(self.active_tracks)
    
    def reset(self) -> None:
        """Reset the tracker state."""
        self.tracker = DeepSort(
            max_age=self.max_age,
            n_init=self.min_hits,
            max_iou_distance=self.iou_threshold
        )
        self.active_tracks.clear()
        self.track_history.clear()
        self.logger.info("Tracker reset successfully")
    
    def get_track_statistics(self) -> Dict[str, Any]:
        """
        Get tracking statistics.
        
        Returns:
            Dictionary containing tracking statistics.
        """
        total_tracks = len(self.track_history)
        active_tracks = len(self.active_tracks)
        
        # Calculate average track length
        if self.track_history:
            avg_track_length = sum(len(history) for history in self.track_history.values()) / total_tracks
        else:
            avg_track_length = 0
        
        return {
            'total_tracks': total_tracks,
            'active_tracks': active_tracks,
            'average_track_length': avg_track_length,
            'track_history_size': len(self.track_history)
        }
