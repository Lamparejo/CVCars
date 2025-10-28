"""
Main video processor that integrates detection, tracking, and counting.
"""
import logging
import time
from typing import Dict, Any, List, Tuple, Optional
import cv2
import numpy as np

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Config
from models.detector import Vehicledetector
from models.tracker import VehicleTracker
from models.counter import VehicleCounter
from utils.video_utils import (
    setup_logging, draw_bounding_box, draw_counting_line,
    get_video_Info, validate_video_file, format_time
)


class VideoProcessor:
    """
    Main video processor class that orchestrates vehicle detection, tracking, and counting.
    """
    
    def __init__(self, model_path: str = Config.YOLO_MODEL,
                 counting_lines: Optional[List[Tuple[Tuple[int, int], Tuple[int, int]]]] = None):
        """
        Initialize the video processor.
        
        Args:
            model_path: Path to the YOLO model file.
            counting_lines: List of counting line coordinates.
        """
        # Setup logging
        self.logger = setup_logging()
        
        # Initialize components
        self.detector = Vehicledetector(model_path)
        self.tracker = VehicleTracker()
        
        # Store counting lines for later dynamic configuration
        self.custom_counting_lines = counting_lines
        
        # Initialize counter with default lines (will be updated when video is loaded)
        self.counter = VehicleCounter(Config.DEFAULT_COUNTING_LINES)
        
        # Processing statistics
        self.stats = {
            'total_frames': 0,
            'processed_frames': 0,
            'processing_time': 0.0,
            'fps': 0.0,
            'video_Info': {},
            'start_time': None,
            'end_time': None,
            'output_path': None
        }
        
        # Ensure output directories exist
        Config.ensure_directories()
        
        self.logger.info("VideoProcessor initialized successfully")
    
    def _setup_counting_lines(self, video_width: int, video_height: int):
        """Setup counting lines based on video dimensions and user preferences."""
        if self.custom_counting_lines is None:
            # Auto-fit: Create a horizontal line across the full width at vertical center
            y_center = video_height // 2
            counting_lines = [((0, y_center), (video_width, y_center))]
        else:
            counting_lines = self.custom_counting_lines
        
        # Update counter with new lines
        self.counter = VehicleCounter(counting_lines)
        self.logger.info(f"Counting lines configured for video size {video_width}x{video_height}")
    
    def process_video(self, input_path: str, output_path: Optional[str] = None,
                     display: bool = False, save_video: bool = True) -> Dict[str, Any]:
        """
        Process a video file for vehicle detection, tracking, and counting.
        
        Args:
            input_path: Path to input video file.
            output_path: Path for output video file.
            display: Whether to display video during processing.
            save_video: Whether to save the processed video.
            
        Returns:
            Dictionary containing processing results and statistics.
        """
        # Validate input
        if not validate_video_file(input_path):
            raise ValueError(f"Invalid video file: {input_path}")
        
        # Get video Information
        self.stats['video_Info'] = get_video_Info(input_path)
        self.logger.info(f"Processing video: {input_path}")
        self.logger.info(f"Video Info: {self.stats['video_Info']}")
        
        # Setup video capture and writer
        cap = cv2.VideoCapture(input_path)
        self.stats['total_frames'] = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Get video dimensions for dynamic counting line configuration
        video_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        video_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Setup dynamic counting lines
        self._setup_counting_lines(video_width, video_height)
        
        # Store output path for results
        self.stats['output_path'] = output_path if save_video else None
        
        writer = None
        actual_output_path = output_path
        if save_video and output_path:
            writer, actual_output_path = self._setup_video_writer(cap, output_path, writer)
            # Update the stats with the actual output path (may have different extension)
            self.stats['output_path'] = actual_output_path
        
        # Reset components
        self.tracker.reset()
        self.counter.reset_counts()
        
        # Processing loop
        self.stats['start_time'] = time.time()
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Skip frames if configured
                if frame_count % Config.frame_SKIP != 0:
                    continue
                
                # Process frame
                processed_frame = self._process_frame(frame, frame_count)
                
                # Save frame if writer is available
                if writer is not None:
                    writer.write(processed_frame)
                
                # Display frame if requested
                if display:
                    cv2.imshow('Vehicle Tracking', processed_frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                
                self.stats['processed_frames'] += 1
                
                # log progress periodically
                if frame_count % 100 == 0:
                    progress = (frame_count / self.stats['total_frames']) * 100
                    self.logger.info(f"Processing progress: {progress:.1f}% ({frame_count}/{self.stats['total_frames']})")
        
        except Exception as e:
            self.logger.error(f"Error during video processing: {e}")
            raise
        
        finally:
            # Cleanup
            cap.release()
            if writer is not None:
                writer.release()
            if display:
                cv2.destroyAllWindows()
            
            self.stats['end_time'] = time.time()
            self.stats['processing_time'] = self.stats['end_time'] - self.stats['start_time']
            self.stats['fps'] = self.stats['processed_frames'] / self.stats['processing_time'] if self.stats['processing_time'] > 0 else 0
        
        return self._generate_results()
    
    def _setup_video_writer(self, cap: cv2.VideoCapture, output_path: str, writer: Optional[cv2.VideoWriter]) -> Tuple[cv2.VideoWriter, str]:
        """Setup video writer for output."""
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # List of codecs to try in order of preference (based on compatibility test)
        codec_options = [
            ('XVID', '.avi'),   # Most reliable for Windows
            ('H264', '.mp4'),   # Good quality and compatibility
            ('MJPG', '.avi'),   # Fallback - always works but larger files
            ('mp4v', '.mp4'),   # Final fallback
        ]
        
        for codec, ext in codec_options:
            try:
                fourcc = cv2.VideoWriter_fourcc(*codec)
                actual_output_path = os.path.splitext(output_path)[0] + ext
                writer = cv2.VideoWriter(actual_output_path, fourcc, fps, (width, height))
                
                if writer.isOpened():
                    self.logger.info(f"Successfully using {codec} codec, output: {actual_output_path}")
                    return writer, actual_output_path
                else:
                    writer.release()
                    self.logger.warning(f"Failed to open writer with {codec} codec")
                    
            except Exception as e:
                self.logger.warning(f"Error with {codec} codec: {e}")
                continue
        
        # If all codecs fail, raise an error
        raise RuntimeError("Could not initialize video writer with any codec")
        return writer
    
    def _process_frame(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        """
        Process a single frame.
        
        Args:
            frame: Input frame.
            frame_number: Current frame number.
            
        Returns:
            Processed frame with annotations.
        """
        # Detect vehicles
        detections = self.detector.detect_vehicles(frame)
        
        # Update tracks
        tracks = self.tracker.update_tracks(detections, frame)
        
        # Update counts
        counts = self.counter.update_counts(tracks)
        
        # Draw annotations
        annotated_frame = self._draw_annotations(frame, tracks, counts)
        
        return annotated_frame
    
    def _draw_annotations(self, frame: np.ndarray, tracks: List[Dict[str, Any]], 
                         counts: Dict[str, int]) -> np.ndarray:
        """
        Draw bounding boxes, track IDs, and counting lines on the frame.
        
        Args:
            frame: Input frame.
            tracks: List of active tracks.
            counts: Current vehicle counts.
            
        Returns:
            Annotated frame.
        """
        annotated_frame = frame.copy()
        
        # Draw bounding boxes and track IDs
        for track in tracks:
            bbox = track['bbox']
            track_id = track['track_id']
            confidence = track.get('confidence', 0.0)
            
            # Use vehicle_class from track info if available, otherwise fallback to detector
            vehicle_class = track.get('vehicle_class')
            if vehicle_class is None:
                class_id = track.get('class_id', 0)
                vehicle_class = self.detector.get_vehicle_class_name(class_id)
            
            annotated_frame = draw_bounding_box(
                annotated_frame, bbox, track_id, vehicle_class, confidence
            )
        
        # Draw counting lines
        for line in self.counter.counting_lines:
            count = counts.get(line.name, 0)
            annotated_frame = draw_counting_line(
                annotated_frame, line.start_point, line.end_point, count
            )
        
        # Draw general statistics
        self._draw_statistics(annotated_frame, tracks, counts)
        
        return annotated_frame
    
    def _draw_statistics(self, frame: np.ndarray, tracks: List[Dict[str, Any]], 
                        counts: Dict[str, int]) -> None:
        """Draw general statistics on the frame."""
        y_offset = 30
        font = Config.FONT
        font_scale = Config.FONT_SCALE
        color = (255, 255, 255)
        thickness = Config.FONT_THICKNESS
        
        # Active tracks
        text = f"Active Tracks: {len(tracks)}"
        cv2.putText(frame, text, (10, y_offset), font, font_scale, color, thickness)
        y_offset += 25
        
        # total count
        total_count = sum(counts.values())
        text = f"total Count: {total_count}"
        cv2.putText(frame, text, (10, y_offset), font, font_scale, color, thickness)
        y_offset += 25
        
        # Processing FPS
        fps = self.stats.get('fps', 0)
        if fps > 0:
            text = f"Processing FPS: {fps:.1f}"
            cv2.putText(frame, text, (10, y_offset), font, font_scale, color, thickness)
    
    def _generate_results(self) -> Dict[str, Any]:
        """Generate comprehensive results dictionary."""
        results = {
            'processing_stats': self.stats.copy(),
            'vehicle_counts': self.counter.get_line_counts(),
            'total_count': self.counter.get_total_count(),
            'crossing_history': self.counter.get_crossing_history(),
            'tracking_stats': self.tracker.get_track_statistics(),
            'counting_stats': self.counter.get_statistics(),
            'output_path': self.stats.get('output_path')  # Include output path for downloads
        }
        
        # Add derived metrics
        if self.stats['processing_time'] > 0:
            results['processing_speed'] = self.stats['processed_frames'] / self.stats['processing_time']
            results['real_time_factor'] = (self.stats['video_Info'].get('duration', 0) / 
                                         self.stats['processing_time'])
        
        self.logger.info("Processing completed successfully")
        self.logger.info(f"total vehicles counted: {results['total_count']}")
        self.logger.info(f"Processing time: {format_time(self.stats['processing_time'])}")
        
        return results
    
    def process_frame_batch(self, frames: List[np.ndarray]) -> List[Dict[str, Any]]:
        """
        Process a batch of frames (useful for API endpoints).
        
        Args:
            frames: List of frames to process.
            
        Returns:
            List of processing results for each frame.
        """
        results = []
        
        for i, frame in enumerate(frames):
            frame_result = {
                'frame_number': i,
                'detections': self.detector.detect_vehicles(frame),
                'tracks': self.tracker.update_tracks(
                    self.detector.detect_vehicles(frame), frame
                )
            }
            
            # Update counts
            counts = self.counter.update_counts(frame_result['tracks'])
            frame_result['counts'] = counts
            
            results.append(frame_result)
        
        return results
    
    def get_current_statistics(self) -> Dict[str, Any]:
        """Get current processing statistics."""
        return {
            'tracker_stats': self.tracker.get_track_statistics(),
            'counter_stats': self.counter.get_statistics(),
            'processing_stats': self.stats.copy()
        }
