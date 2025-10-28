# Technical Documentation - Traffic Analysis System

## System Architecture

### Architecture Overview

The system is based on a modular architecture that separates responsibilities between different components:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Detector      │    │    Tracker      │    │    Counter      │
│   (YOLOv8)      │───▶│   (DeepSORT)    │───▶│   (Crossing)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Video Processor                              │
│                  (Main Orchestrator)                           │
└─────────────────────────────────────────────────────────────────┘
         │                                              │
         ▼                                              ▼
┌─────────────────┐                            ┌─────────────────┐
│   CLI Interface │                            │    Dashboard    │
│    (main.py)    │                            │   (Streamlit)   │
└─────────────────┘                            └─────────────────┘
```

### Main Components

#### 1. VehicleDetector (src/models/detector.py)

**Responsibility**: Vehicle detection in individual frames using YOLOv8.

**Main Methods**:
- `detect_vehicles(frame)`: Detects vehicles in the frame
- `get_vehicle_class_name(class_id)`: Maps class IDs to names
- `preprocess_frame(frame)`: Frame preprocessing

**Configuration**:
- Configurable YOLO model (nano, small, medium, large)
- Adjustable confidence threshold
- Filter by specific vehicle classes

#### 2. VehicleTracker (src/models/tracker.py)

**Responsibility**: Object tracking between frames using DeepSORT.

**Main Methods**:
- `update_tracks(detections, frame)`: Updates tracks with new detections
- `get_track_history(track_id)`: Gets track position history
- `get_track_statistics()`: Tracking statistics

**DeepSORT Algorithm**:
- Kalman filter for movement prediction
- Neural network for appearance features
- Hungarian algorithm for data association

#### 3. VehicleCounter (src/models/counter.py)

**Responsibility**: Vehicle counting based on line crossing.

**Main Methods**:
- `update_counts(tracks)`: Updates counts based on active tracks
- `add_counting_line(start, end)`: Adds new counting line
- `get_crossing_history()`: Complete crossing history

**Counting Algorithm**:
```python
def check_line_crossing(previous_pos, current_pos, line):
    # Check intersection between trajectory and counting line
    return line_intersection(previous_pos, current_pos, line.start, line.end)
```

#### 4. VideoProcessor (src/processor.py)

**Responsibility**: Orchestration of all components and video processing.

**Processing Pipeline**:
1. Component initialization
2. Frame-by-frame processing loop:
   - Vehicle detection
   - Track updates
   - Crossing counts
   - Frame annotation
3. Results and statistics generation

## Implemented Algorithms

### YOLOv8 (You Only Look Once v8)

**Features**:
- Real-time object detection
- Convolutional neural network architecture
- Single-pass detection
- Support for 80 COCO dataset classes

**Detection Process**:
1. Frame resizing for network input
2. Inference through neural network
3. Post-processing with Non-Maximum Suppression (NMS)
4. Filtering by confidence and classes of interest

### DeepSORT (Simple Online and Realtime Tracking with Deep Association Metric)

**Components**:

1. **Kalman Filter**:
   - State: `[x, y, a, h, ẋ, ẏ, ȧ, ḣ]`
   - x, y: bounding box center
   - a: aspect ratio
   - h: height
   - ẋ, ẏ, ȧ, ḣ: corresponding velocities

2. **Feature Neural Network**:
   - Extracts appearance features from detections
   - Enables robust association even with occlusions
   - Typical dimension: 128 features

3. **Data Association**:
   - Combines Mahalanobis distance (movement) with cosine distance (appearance)
   - Hungarian algorithm for association optimization
   - Management of lost and new tracks

### Line Crossing Algorithm

**Concept**: Uses line intersection to detect when a vehicle crosses the area of interest.

```python
def line_intersection(p1, p2, p3, p4):
    """
    Checks if lines (p1,p2) and (p3,p4) intersect
    p1, p2: vehicle trajectory points
    p3, p4: counting line points
    """
    def ccw(A, B, C):
        return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
    
    return ccw(p1, p3, p4) != ccw(p2, p3, p4) and ccw(p1, p2, p3) != ccw(p1, p2, p4)
```

## Data Structure

### Detection
```python
Detection = {
    'bbox': [left, top, width, height],
    'confidence': float,
    'class_id': int
}
```

### Track
```python
Track = {
    'track_id': int,
    'bbox': [left, top, width, height],
    'confidence': float,
    'class_id': int,
    'centroid': (x, y),
    'history': [(x1, y1), (x2, y2), ...]
}
```

### Crossing Event
```python
CrossingEvent = {
    'track_id': int,
    'line_name': str,
    'vehicle_class': str,
    'confidence': float,
    'position': (x, y),
    'timestamp': datetime
}
```

## Configurations and Parameters

### Detection Parameters
- **CONFIDENCE_THRESHOLD**: 0.5 (default)
  - Low values: more detections, more false positives
  - High values: fewer detections, more false negatives

- **IOU_THRESHOLD**: 0.45 (for NMS)
  - Controls suppression of overlapping detections

### Tracking Parameters
- **MAX_AGE**: 30 frames
  - Maximum time without detection before removing track
  
- **MIN_HITS**: 3 detections
  - Minimum detections to confirm track
  
- **IOU_THRESHOLD_TRACKING**: 0.3
  - Threshold for IoU-based association

### Performance Optimization

#### Acceleration Strategies

1. **Frame Skipping**:
   ```python
   FRAME_SKIP = 2  # Process every 2 frames
   ```

2. **Resizing**:
   ```python
   # Reduce resolution for faster processing
   frame_resized = cv2.resize(frame, (640, 480))
   ```

3. **GPU Usage**:
   ```python
   # YOLO automatically uses GPU if available
   model = YOLO('yolov8n.pt')  # Loads on GPU if CUDA available
   ```

#### Performance Benchmarks

| Model | FPS (CPU) | FPS (GPU) | Precision mAP |
|--------|-----------|-----------|--------------|
| YOLOv8n | 45 | 155 | 37.3 |
| YOLOv8s | 35 | 130 | 44.9 |
| YOLOv8m | 25 | 95 | 50.2 |
| YOLOv8l | 15 | 70 | 52.9 |

## Error Handling and Logging

### Logging System

```python
import logging

# Default configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/vehicle_tracking.log'),
        logging.StreamHandler()
    ]
)
```

### Log Types

- **INFO**: Normal operations, progress
- **WARNING**: Non-critical anomalous situations
- **ERROR**: Errors that prevent normal operation
- **DEBUG**: Detailed information for debugging

### Exception Handling

```python
try:
    results = processor.process_video(input_path)
except FileNotFoundError:
    logger.error(f"Video file not found: {input_path}")
except cv2.error as e:
    logger.error(f"OpenCV error: {e}")
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise
```

## Metrics and Validation

### Detection Metrics

- **Precision**: TP / (TP + FP)
- **Recall**: TP / (TP + FN)
- **mAP (mean Average Precision)**: Standard metric for detection

### Tracking Metrics

- **MOTA (Multiple Object Tracking Accuracy)**
- **MOTP (Multiple Object Tracking Precision)**
- **ID Switches**: Number of identity changes
- **Fragmentation**: Broken tracks

### Counting Metrics

- **Counting Accuracy**: |real_count - detected_count| / real_count
- **False Positive Rate**: Vehicles counted incorrectly
- **False Negative Rate**: Vehicles not counted

## Integration and APIs

### Programmatic API

```python
from src.processor import VideoProcessor

# Basic processing
processor = VideoProcessor()
results = processor.process_video('input.mp4')

# Custom processing
processor = VideoProcessor(
    model_path='yolov8m.pt',
    counting_lines=[((100, 200), (500, 200))]
)

# processing in lote
batch_results = processor.process_frame_batch(frames)
```

### Results formatting

```python
results = {
    'total_count': int,
    'vehicle_counts': {'Line_1': int, 'Line_2': int},
    'crossing_history': [CrossingEvent, ...],
    'tracking_stats': {
        'total_tracks': int,
        'active_tracks': int,
        'average_track_length': float
    },
    'processing_stats': {
        'total_frames': int,
        'processed_frames': int,
        'processing_time': float,
        'fps': float
    }
}
```

## Deployment and Production

### System Requirements

**Minimum**:
- CPU: 4 cores, 2.5GHz
- RAM: 8GB
- GPU: Optional (CUDA compatible)
- Storage: 10GB free

**Recommended**:
- CPU: 8 cores, 3.0GHz+
- RAM: 16GB+
- GPU: RTX 3060 or higher
- Storage: SSD with 50GB+

### Monitoring

- **Logs**: Automatic log rotation
- **Metrics**: Processing time, memory usage
- **Alerts**: Critical errors, degraded performance

## Advanced Troubleshooting

### Performance Issues

1. **High CPU/GPU usage**:
   - Reduce input resolution
   - Use smaller model (yolov8n)
   - Implement frame skipping

2. **Insufficient memory**:
   - Process in smaller batches
   - Limit track history
   - Use explicit garbage collection

3. **Low accuracy**:
   - Adjust confidence threshold
   - Use larger model (yolov8l)
   - Improve input video quality

### Debugging

```python
# Enable detailed logs
logging.getLogger().setLevel(logging.DEBUG)

# Detection visualization
processor.debug_mode = True

# Save intermediate frames
processor.save_debug_frames = True
```
