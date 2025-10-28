# Source Code Directory

This directory contains the core application source code for the CVCars traffic analysis system.

## Directory Structure

```
src/
├── processor.py           # Main video processing engine
├── image_processor.py     # Image analysis module
├── config.py             # System configuration settings
├── dashboard/            # Web interface components
├── models/              # AI model implementations
└── utils/               # Utility functions and helpers
```

## Core Modules

### `processor.py`
Main video processing engine that orchestrates:
- Frame-by-frame video analysis
- Vehicle detection and tracking integration
- Counting line management
- Results compilation and export

### `image_processor.py`
Standalone image analysis module for:
- Single image vehicle detection
- Statistical analysis of detected vehicles
- Image annotation and visualization

### `config.py`
Centralized configuration management:
- Model parameters and paths
- Detection thresholds
- Output settings
- System constants

## Module Dependencies

- **OpenCV**: Video/image processing
- **Ultralytics**: YOLOv8 model integration
- **NumPy**: Numerical operations
- **Pandas**: Data manipulation

## Usage Examples

```python
# Video processing
from processor import VideoProcessor
processor = VideoProcessor()
results = processor.process_video('input.mp4')

# Image processing
from image_processor import ImageProcessor
processor = ImageProcessor()
results = processor.process_image('input.jpg')
```

## Architecture Notes

The source code follows object-oriented design principles with clear separation of concerns:
- Detection logic isolated in models/
- UI components separated in dashboard/
- Utility functions centralized in utils/
- Configuration externalized in config.py
