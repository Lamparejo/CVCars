# Models Directory

This directory contains AI model implementations and related classes for vehicle detection and tracking.

## Directory Purpose

Houses the core artificial intelligence components:
- Vehicle detection models (YOLOv8)
- Object tracking algorithms (DeepSORT)
- Vehicle classification and counting logic
- Model management and optimization utilities

## Key Components

### Detection Models
- **YOLOv8 Integration**: State-of-the-art object detection
- **Multi-class Support**: Cars, motorcycles, buses, trucks
- **Configurable Confidence**: Adjustable detection thresholds
- **GPU Acceleration**: CUDA support for faster processing

### Tracking Algorithms
- **DeepSORT Implementation**: Consistent object tracking
- **Identity Management**: Prevents duplicate counting
- **Motion Prediction**: Kalman filter-based tracking
- **Appearance Features**: Deep learning-based re-identification

### Counting Logic
- **Virtual Lines**: Configurable counting zones
- **Direction Detection**: Bidirectional traffic analysis
- **Statistical Analysis**: Real-time metrics calculation
- **Event Logging**: Detailed crossing history

## Model Files

The system supports multiple YOLO model variants:
- **yolov8n.pt**: Nano - fastest processing (45+ FPS)
- **yolov8s.pt**: Small - balanced performance (35+ FPS)
- **yolov8m.pt**: Medium - higher accuracy (25+ FPS)
- **yolov8l.pt**: Large - maximum accuracy (15+ FPS)

## Performance Characteristics

| Model | Size | Parameters | mAP | CPU FPS | GPU FPS |
|-------|------|------------|-----|---------|---------|
| YOLOv8n | 6MB | 3.2M | 94.2% | 45+ | 155+ |
| YOLOv8s | 22MB | 11.2M | 95.8% | 35+ | 130+ |
| YOLOv8m | 52MB | 25.9M | 96.9% | 25+ | 95+ |
| YOLOv8l | 88MB | 43.7M | 97.4% | 15+ | 75+ |

## Usage Examples

```python
# Load detection model
from models.detector import VehicleDetector
detector = VehicleDetector(model_path="yolov8n.pt")

# Initialize tracker
from models.tracker import VehicleTracker
tracker = VehicleTracker()

# Setup counting system
from models.counter import VehicleCounter
counter = VehicleCounter(lines=[(0, 300), (640, 300)])
```

## Configuration

Models can be configured for:
- **Confidence Thresholds**: Detection sensitivity
- **Class Filtering**: Specific vehicle types
- **Input Resolution**: Processing image size
- **Tracking Parameters**: Identity switching tolerance
