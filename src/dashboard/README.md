# Dashboard Directory

This directory contains the web-based user interface components for the CVCars system.

## Directory Purpose

Provides a modern, interactive web dashboard built with Streamlit for:
- Video and image upload and processing
- Real-time analysis visualization
- Parameter configuration
- Results exploration and export

## Key Components

### `app.py`
Main dashboard application featuring:
- File upload interface (drag-and-drop)
- Real-time processing status
- Interactive parameter controls
- Results visualization and analysis
- Export functionality for processed data

## Features

### User Interface
- **Responsive Design**: Adapts to different screen sizes
- **Intuitive Controls**: User-friendly parameter adjustment
- **Progress Tracking**: Real-time processing status updates
- **Visual Feedback**: Clear status indicators and messages

### Functionality
- **Multi-format Support**: Handles various video and image formats
- **Interactive Visualizations**: Plotly-based charts and graphs
- **Real-time Configuration**: Dynamic parameter adjustment
- **Export Options**: JSON data and processed video downloads

### Technical Implementation
- **Streamlit Framework**: Modern web interface
- **Session Management**: Persistent user state
- **Asynchronous Processing**: Non-blocking operations
- **Error Handling**: Graceful failure management

## Usage

Launch the dashboard:
```bash
python scripts/run_dashboard.py
```

Access at: http://localhost:8501

## Dashboard Sections

1. **Upload Interface**: File selection and basic information
2. **Configuration Panel**: Parameter adjustment sidebar
3. **Processing Status**: Real-time progress tracking
4. **Results Display**: Charts, statistics, and visualizations
5. **Export Options**: Download processed files and data

## Customization

The dashboard supports:
- Theme customization via Streamlit configuration
- Parameter range adjustments
- Custom visualization layouts
- Branding and styling modifications
