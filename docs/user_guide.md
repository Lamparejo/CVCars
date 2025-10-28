# Traffic Analysis System - User Guide

## Quick Start

### 1. Installation
```bash
# Clone and install dependencies
git clone <repository>
cd LogisticOptimization
pip install -r requirements.txt
```

### 2. Basic Usage
```bash
# Process video via CLI
python main.py video.mp4

# Open web dashboard
python main.py --dashboard
```

## Web Dashboard

### Main Features

1. **Video Upload**: Drag-and-drop interface to load videos
2. **Parameter Configuration**: Adjust model, confidence and counting lines
3. **Real-time Processing**: Track processing progress
4. **Interactive Visualizations**: Detailed charts and metrics
5. **Downloads**: Download results and processed video

### How to Use

1. **Access** `http://localhost:8501` after running the dashboard
2. **Configure** parameters in sidebar:
   - YOLO model (speed vs accuracy)
   - Confidence threshold (0.1 - 1.0)
   - Counting line position
3. **Load** your traffic video
4. **Click** "Process Video"
5. **Wait** for processing (time varies with video size)
6. **Explore** the results in visualizations
7. **Download** the results in JSON or the processed video

## Important Parameters

### YOLOv8 Models
- **yolov8n.pt**: Fastest, good accuracy
- **yolov8s.pt**: Balanced
- **yolov8m.pt**: More accurate, slower

### Confidence Threshold
- **0.3-0.5**: More detections, possible false positives
- **0.5-0.7**: Balanced (Recommended)
- **0.7-0.9**: Fewer detections, higher accuracy

## Results Interpretation

### Main Metrics
- **Total vehicles**: Total count across all lines
- **Count by Line**: Specific vehicles per counting line
- **Active Tracks**: Vehicles being monitored simultaneously
- **Processing FPS**: Processing speed

### Visualizations
- **Bar Chart**: Distribution by line
- **Pie Chart**: Proportion between lines
- **Timeline**: Crossings over time
- **Distribution by Type**: Cars, motorcycles, buses, trucks

## Usage Tips

### For Better Accuracy
- Use videos with good quality and lighting
- Position counting lines perpendicular to traffic flow
- Adjust confidence threshold based on environment
- Use larger models (yolov8m) for complex scenarios

### For Better Performance
- Use yolov8n model for fast processing
- Reduce resolution of very large videos
- Process short videos first to test configurations

## Troubleshooting

### Common Issues
- **Video doesn't load**: Check format (MP4, AVI, MOV, MKV)
- **Slow processing**: Use smaller model or reduce resolution
- **Inaccurate counting**: Adjust line position and confidence threshold
- **Memory error**: Process smaller videos or use nano model

### Logs and Debug
- Logs are automatically saved in `logs/`
- Use logs to identify specific problems
- Dashboard shows real-time status during processing
