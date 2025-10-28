"""
Vehicle counting logic for crossing lines.
"""
import logging
from typing import List, Tuple, Set, Dict, Any, Optional
from dataclasses import dataclass, field

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.video_utils import line_intersection


@dataclass
class CountingLine:
    """Represents a counting line with its coordinates and statistics."""
    start_point: Tuple[int, int]
    end_point: Tuple[int, int]
    name: str = "Line"
    vehicle_count: int = 0
    crossed_tracks: Set[int] = field(default_factory=set)


class VehicleCounter:
    """
    Vehicle counting class for tracking vehicles crossing defined lines.
    """
    
    def __init__(self, counting_lines: Optional[List[Tuple[Tuple[int, int], Tuple[int, int]]]] = None):
        """
        Initialize the vehicle counter.
        
        Args:
            counting_lines: List of counting line coordinates as ((x1, y1), (x2, y2)).
        """
        self.logger = logging.getLogger(__name__)
        
        # Initialize counting lines
        self.counting_lines: List[CountingLine] = []
        if counting_lines:
            for i, (start, end) in enumerate(counting_lines):
                line = CountingLine(
                    start_point=start,
                    end_point=end,
                    name=f"Line_{i+1}"
                )
                self.counting_lines.append(line)
        
        # Track previous positions for crossing detection
        self.previous_positions: Dict[int, Tuple[int, int]] = {}
        
        # Statistics
        self.total_crossings = 0
        self.crossing_history: List[Dict[str, Any]] = []
        
        self.logger.info(f"VehicleCounter initialized with {len(self.counting_lines)} counting lines")
    
    def add_counting_line(self, start_point: Tuple[int, int], end_point: Tuple[int, int], 
                         name: Optional[str] = None) -> None:
        """
        Add a new counting line.
        
        Args:
            start_point: Start coordinates of the line.
            end_point: End coordinates of the line.
            name: Optional name for the line.
        """
        if name is None:
            name = f"Line_{len(self.counting_lines) + 1}"
        
        line = CountingLine(
            start_point=start_point,
            end_point=end_point,
            name=name
        )
        self.counting_lines.append(line)
        self.logger.info(f"Added counting line: {name}")

    def update_counts(self, tracks: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Update vehicle counts based on current tracks.
        
        Args:
            tracks: List of active tracks with position Information.
            
        Returns:
            Dictionary with line names and their current counts.
        """
        current_counts = {}
        
        for track in tracks:
            track_id = track['track_id']
            current_centroid = track['centroid']
            
            # Check if we have a previous position for this track
            if track_id in self.previous_positions:
                previous_centroid = self.previous_positions[track_id]
                
                # Check crossing for each counting line
                for line in self.counting_lines:
                    if self._check_line_crossing(track_id, previous_centroid, 
                                                current_centroid, line):
                        self._record_crossing(track_id, line, track)
            
            # Update previous position
            self.previous_positions[track_id] = current_centroid
        
        # Prepare return dictionary
        for line in self.counting_lines:
            current_counts[line.name] = line.vehicle_count
        
        return current_counts
    
    def _check_line_crossing(self, track_id: int, previous_pos: Tuple[int, int], 
                           current_pos: Tuple[int, int], line: CountingLine) -> bool:
        """
        Check if a track has crossed a counting line.
        
        Args:
            track_id: Unique track identifier.
            previous_pos: Previous centroid position.
            current_pos: Current centroid position.
            line: Counting line to check.
            
        Returns:
            True if the track crossed the line, False otherwise.
        """
        # Skip if track already crossed this line
        if track_id in line.crossed_tracks:
            return False
        
        # Check if the movement path intersects with the counting line
        return line_intersection(previous_pos, current_pos, 
                               line.start_point, line.end_point)
    
    def _record_crossing(self, track_id: int, line: CountingLine, track_Info: Dict[str, Any]) -> None:
        """
        Record a vehicle crossing event.
        
        Args:
            track_id: Unique track identifier.
            line: Counting line that was crossed.
            track_Info: Complete track Information.
        """
        # Mark track as having crossed this line
        line.crossed_tracks.add(track_id)
        line.vehicle_count += 1
        self.total_crossings += 1
        
        # Record crossing event
        crossing_event = {
            'track_id': track_id,
            'line_name': line.name,
            'vehicle_class': track_Info.get('class_id', 'unknown'),
            'confidence': track_Info.get('confidence', 0.0),
            'position': track_Info['centroid'],
            'timestamp': None  # Will be set by the processor
        }
        self.crossing_history.append(crossing_event)

        self.logger.info(f"Vehicle crossing recorded - Track ID: {track_id}, Line: {line.name}")

    def get_total_count(self) -> int:
        """
        Get total count across all lines.
        
        Returns:
            total vehicle count.
        """
        return sum(line.vehicle_count for line in self.counting_lines)
    
    def get_line_counts(self) -> Dict[str, int]:
        """
        Get individual counts for each line.
        
        Returns:
            Dictionary mapping line names to their counts.
        """
        return {line.name: line.vehicle_count for line in self.counting_lines}
    
    def get_crossing_history(self) -> List[Dict[str, Any]]:
        """
        Get the complete crossing history.
        
        Returns:
            List of crossing events.
        """
        return self.crossing_history.copy()
    
    def reset_counts(self) -> None:
        """Reset all counts and tracking data."""
        for line in self.counting_lines:
            line.vehicle_count = 0
            line.crossed_tracks.clear()
        
        self.previous_positions.clear()
        self.total_crossings = 0
        self.crossing_history.clear()

        self.logger.info("All counts reset")

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive counting statistics.
        
        Returns:
            Dictionary containing various statistics.
        """
        line_stats = []
        for line in self.counting_lines:
            line_stats.append({
                'name': line.name,
                'count': line.vehicle_count,
                'unique_tracks': len(line.crossed_tracks)
            })
        
        return {
            'total_crossings': self.total_crossings,
            'total_lines': len(self.counting_lines),
            'line_statistics': line_stats,
            'crossing_events': len(self.crossing_history),
            'active_tracks': len(self.previous_positions)
        }
