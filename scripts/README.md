# Scripts Directory

This directory contains executable scripts for running and managing the CVCars system.

## Directory Structure

```
scripts/
├── run_dashboard.py          # Launch web dashboard
├── run_cli.py               # Command-line interface
├── run_dashboard_quiet.py   # Silent dashboard launcher
├── setup.py                # System setup utilities
├── download_model.py        # Model download helper
└── experiments/            # Testing and validation scripts
```

## Script Descriptions

### `run_dashboard.py`
Primary web interface launcher:
- Starts Streamlit dashboard on localhost:8501
- Provides full GUI access to all system features
- Recommended for interactive analysis

### `run_cli.py` 
Command-line processing interface:
- Batch video processing capabilities
- Configurable parameters via command arguments
- Suitable for automated workflows and scripting

### `run_dashboard_quiet.py`
Silent dashboard launcher for production environments:
- Suppresses verbose output
- Optimized for background service deployment

### `setup.py`
System initialization and configuration:
- Environment validation
- Dependency verification
- Initial system setup

### `download_model.py`
Model management utility:
- Downloads required YOLO models
- Verifies model integrity
- Manages model cache

## Usage Examples

```bash
# Launch web dashboard
python scripts/run_dashboard.py

# Process video via CLI
python scripts/run_cli.py data/input/video.mp4

# Setup system
python scripts/setup.py
```

## Experiments Subdirectory

Contains validation and testing scripts:
- System integration tests
- Performance benchmarks
- Model accuracy validation
- Debugging utilities

See `experiments/README.md` for detailed information.
