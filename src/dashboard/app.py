"""
Streamlit dashboard for the Vehicle Tracking and Counting System.
"""
# Import silent configurations first
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.quiet_config import setup_quiet_environment, configure_streamlit_quiet

# Apply silent configurations
setup_quiet_environment()
configure_streamlit_quiet()

import json
import time
from typing import Dict, Any

import streamlit as st
import pandas as pd
import plotly.express as px
import cv2

from processor import VideoProcessor
from config import Config


def create_safe_dataframe(data_dict: Dict) -> pd.DataFrame:
    """
    Create a DataFrame with consistent string types to avoid Arrow conversion errors.
    """
    # Convert all values to strings if they are in a 'Value' column
    if 'Value' in data_dict:
        data_dict = data_dict.copy()  # Don't modify original dict
        data_dict['Value'] = [str(val) for val in data_dict['Value']]
    
    return pd.DataFrame(data_dict)


class VehicleTrackingdashboard:
    """
    Streamlit dashboard for vehicle tracking and counting system.
    """
    
    def __init__(self):
        """Initialize the dashboard."""
        self.processor = None
        self.results = None
        
        # Configure Streamlit page
        st.set_page_config(
            page_title="Urban Traffic Analysis System",
            page_icon="🚗",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Custom CSS
        self._apply_custom_styles()
    
    def _apply_custom_styles(self):
        """Apply custom CSS styles."""
        st.markdown("""
        <style>
        .main-header {
            font-size: 3rem;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
            font-weight: bold;
        }
        
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            border-left: 4px solid #1f77b4;
            margin: 0.5rem 0;
        }
        
        .stAlert {
            margin-top: 1rem;
        }
        
        .sidebar .sidebar-content {
            background-color: #fafafa;
        }
        
        .status-success {
            background-color: #d4edda;
            color: #155724;
            padding: 0.75rem;
            border-radius: 0.25rem;
            border: 1px solid #c3e6cb;
        }
        
        .status-processing {
            background-color: #fff3cd;
            color: #856404;
            padding: 0.75rem;
            border-radius: 0.25rem;
            border: 1px solid #ffeaa7;
        }
        
        .status-error {
            background-color: #f8d7da;
            color: #721c24;
            padding: 0.75rem;
            border-radius: 0.25rem;
            border: 1px solid #f5c6cb;
        }
        </style>
        """, unsafe_allow_html=True)
    
    def run(self):
        """Run the dashboard."""
        # Header
        st.markdown('<h1 class="main-header">Urban Traffic Analysis System</h1>', 
                   unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem; color: #666;">
                Automated system for vehicle counting and tracking using YOLOv8 and DeepSORT
        </div>
        """, unsafe_allow_html=True)
        
        # Sidebar
        self._create_sidebar()
        
        # Automatic reprocessing indicator
        if st.session_state.get('auto_reprocessing', False):
            st.info("Reprocessing with new configurations...")
        
        # Main content
        # Check if there are available results (video or image)
        has_results = (st.session_state.get('processing_complete', False) and 
                      (st.session_state.get('results') or st.session_state.get('image_results')))
        
        if has_results:
            self._display_results()
        else:
            self._display_Upload_interface()
    
    def _create_sidebar(self):
        """Create sidebar with configuration options."""
        st.sidebar.header("Configuration")
        
        # Store previous configurations to detect changes
        prev_config = st.session_state.get('current_config', {})
        
        # Model selection
        st.sidebar.subheader("Detection Model")
        model_option = st.sidebar.selectbox(
            "Select YOLO model:",
            ["yolov8n.pt (Fast)", "yolov8s.pt (Balanced)", "yolov8m.pt (Accurate)"],
            help="Larger models are more accurate but process slower"
        )
        
        model_map = {
            "yolov8n.pt (Fast)": "yolov8n.pt",
            "yolov8s.pt (Balanced)": "yolov8s.pt", 
            "yolov8m.pt (Accurate)": "yolov8m.pt"
        }
        st.session_state.model_path = model_map[model_option]
        
        # Detection parameters
        st.sidebar.subheader("Detection Parameters")
        
        # Initialize with default configuration value if it doesn't exist
        if 'confidence_threshold' not in st.session_state:
            st.session_state.confidence_threshold = Config.CONFIDENCE_THRESHOLD
        
        st.session_state.confidence_threshold = st.sidebar.slider(
            "Confidence Threshold:",
            min_value=0.01,
            max_value=1.0,
            value=st.session_state.confidence_threshold,
            step=0.01,
            help="Minimum confidence to consider a detection valid"
        )
        
        # Counting line configuration
        st.sidebar.subheader("Counting Line")
        line_preset = st.sidebar.selectbox(
            "Line configuration:",
            ["Auto-fit (Recommended)", "Horizontal Center", "Vertical Center", "Custom"]
        )
        
        if line_preset == "Custom":
            st.sidebar.write("Line coordinates:")
            x1 = st.sidebar.number_input("X1:", value=0, min_value=0)
            y1 = st.sidebar.number_input("Y1:", value=300, min_value=0)
            x2 = st.sidebar.number_input("X2:", value=640, min_value=0)
            y2 = st.sidebar.number_input("Y2:", value=300, min_value=0)
            st.session_state.counting_lines = [((x1, y1), (x2, y2))]
        else:
            st.session_state.counting_lines = None  # Use dynamic based on video size
        
        # Processing options
        st.sidebar.subheader("Processing Options")
        st.session_state.save_output = st.sidebar.checkbox(
            "Save processed video", 
            value=True,
            help="Save video with tracking annotations"
        )
        
        st.session_state.auto_reprocess_enabled = st.sidebar.checkbox(
            "Automatic Reprocessing", 
            value=True,
            help="Automatically reprocess when configurations change"
        )
        
        # Manual reprocessing button
        if st.session_state.get('Uploaded_file_path'):
            if st.sidebar.button("Reprocess Now", type="secondary", key="manual_reprocess"):
                st.sidebar.info("Reprocessing...")
                self._auto_reprocess()
        
        # Current configuration
        current_config = {
            'model_path': st.session_state.model_path,
            'confidence_threshold': st.session_state.confidence_threshold,
            'counting_lines': st.session_state.counting_lines,
            'save_output': st.session_state.save_output
        }
        
        # Detect configuration changes (only if auto reprocess is enabled)
        if st.session_state.get('auto_reprocess_enabled', True):
            config_changed = self._detect_config_changes(prev_config, current_config)
            
            # If there's loaded file, processed results and configurations changed
            has_file = st.session_state.get('Uploaded_file_path')
            has_results = st.session_state.get('processing_complete', False)
            
            # Only auto-reprocess if not currently processing and user isn't actively clicking buttons
            if (config_changed and has_file and has_results and 
                not st.session_state.get('is_processing', False)):
                
                # Set processing flag to prevent multiple auto-reprocessing
                st.session_state.is_processing = True
                st.sidebar.info("Configuration changed - reprocessing automatically...")
                self._auto_reprocess()
                st.session_state.is_processing = False
        
        # Store current configuration
        st.session_state.current_config = current_config
        
        # System Info
        st.sidebar.subheader("System Information")
        st.sidebar.info("""
        **Detection Model:** YOLOv8
        **Tracking Algorithm:** DeepSORT
        **Vehicle Classes:** Cars, Motorcycles, Buses, Trucks
        **Version:** 1.0.0
        """)
    
    def _detect_config_changes(self, prev_config: dict, current_config: dict) -> bool:
        """
        Detect if there were configuration changes.
        
        Args:
            prev_config: Previous configuration
            current_config: Current configuration
            
        Returns:
            True if there were changes
        """
        if not prev_config:
            return False
        
        # Check each relevant parameter
        relevant_keys = ['model_path', 'confidence_threshold', 'counting_lines']
        
        changed_keys = []
        for key in relevant_keys:
            old_val = prev_config.get(key)
            new_val = current_config.get(key)
            
            # For numeric values, check significant difference
            if key == 'confidence_threshold':
                if old_val is not None and new_val is not None:
                    if abs(float(old_val) - float(new_val)) > 0.05:  # More significant difference required
                        changed_keys.append(f"{key}: {old_val:.3f} → {new_val:.3f}")
            else:
                if old_val != new_val:
                    changed_keys.append(f"{key}: {old_val} → {new_val}")
        
        return len(changed_keys) > 0
    
    def _auto_reprocess(self):
        """Automatically reprocess when configurations change."""
        file_path = st.session_state.get('Uploaded_file_path')
        file_type = st.session_state.get('file_type')
        
        if not file_path or not file_type:
            st.sidebar.error("No file loaded for reprocessing")
            return
        
        # Check if file still exists
        if not os.path.exists(file_path):
            st.sidebar.error("File not found")
            return
        
        try:
            st.sidebar.warning("Reprocessing with new configurations...")
            
            if file_type == "Image":
                # Use existing image processing function
                self._process_image(file_path)
            else:
                # Use existing video processing function
                self._process_video(file_path)
                
        except Exception as e:
            st.sidebar.error(f"Reprocessing Error: {e}")
            import traceback
            st.sidebar.error(f"Debug: {traceback.format_exc()}")
    
    def _process_image_auto(self, image_path: str):
        """DEPRECATED: Use _process_image instead."""
        self._process_image(image_path)
    
    def _process_video_auto(self, video_path: str):
        """DEPRECATED: Use _process_video instead.""" 
        self._process_video(video_path)
    
    def _display_Upload_interface(self):
        """Display video Upload interface."""
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.subheader("File Upload")
            
            # File type selector
            file_type = st.radio(
                "Select file type:",
                ["Video", "Image"],
                horizontal=True
            )
            
            if file_type == "Video":
                Uploaded_file = st.file_uploader(
                    "Select a video file:",
                    type=['mp4', 'avi', 'mov', 'mkv'],
                    help="Supported formats: MP4, AVI, MOV, MKV"
                )
            else:
                Uploaded_file = st.file_uploader(
                    "Select an image:",
                    type=['jpg', 'jpeg', 'png', 'bmp'],
                    help="Supported formats: JPG, PNG, BMP"
                )
            
            if Uploaded_file is not None:
                # Check file size (maximum 100MB)
                if Uploaded_file.size > 100 * 1024 * 1024:
                    st.error("File too large! Maximum allowed: 100MB")
                    return None
                
                try:
                    # Save uploaded file temporarily
                    file_extension = Uploaded_file.name.split('.')[-1].lower()
                    
                    # Check allowed extension
                    allowed_extensions = {
                        "Video": ['mp4', 'avi', 'mov', 'mkv'],
                        "Image": ['jpg', 'jpeg', 'png', 'bmp']
                    }
                    
                    if file_extension not in allowed_extensions.get(file_type, []):
                        st.error(f"Unsupported file format: {file_extension}")
                        return None
                    
                    # Create temporary directory if it doesn't exist
                    temp_dir = "data/temp"
                    os.makedirs(temp_dir, exist_ok=True)
                    
                    # Save file with unique name
                    import time
                    timestamp = int(time.time())
                    filename = f"uploaded_{timestamp}.{file_extension}"
                    tmp_path = os.path.join(temp_dir, filename)
                    
                    with open(tmp_path, "wb") as f:
                        f.write(Uploaded_file.read())
                    
                    # Store file info in session state
                    st.session_state.Uploaded_file_path = tmp_path
                    st.session_state.file_type = file_type
                    st.session_state.file_name = Uploaded_file.name
                    
                    # Display file info based on type
                    if file_type == "Video":
                        self._display_video_Info(tmp_path)
                    else:
                        self._display_image_Info(tmp_path)
                    
                    return tmp_path
                    
                except Exception as e:
                    st.error(f"Error processing file: {e}")
                    return None
        
        # Processing buttons if file is loaded
        if st.session_state.get('Uploaded_file_path'):
            st.markdown("---")
            st.subheader("Processing")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.session_state.get('file_type') == "Image":
                    if st.button("Analyze Image", type="primary", use_container_width=True, key="process_uploaded_image", disabled=st.session_state.get('is_processing', False)):
                        self._process_image(st.session_state.Uploaded_file_path)
                else:
                    if st.button("Process Video", type="primary", use_container_width=True, key="process_uploaded_video", disabled=st.session_state.get('is_processing', False)):
                        self._process_video(st.session_state.Uploaded_file_path)
            
            with col2:
                if st.button("Remove File", type="secondary", use_container_width=True, key="remove_uploaded_file"):
                    # Clear session state properly
                    keys_to_remove = ['Uploaded_file_path', 'file_type', 'file_name', 'processing_complete', 
                                    'results', 'image_results', 'is_processing', 'current_config']
                    for key in keys_to_remove:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.rerun()
    
    def _display_video_Info(self, video_path: str):
        """Display video information."""
        cap = cv2.VideoCapture(video_path)
        if cap.isOpened():
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0
            
            cap.release()
            
            # Video information
            st.info(f"""
            **Video Information:**
            - **Duration:** {duration:.2f} seconds
            - **Resolution:** {width}x{height}
            - **FPS:** {fps:.2f}
            - **Total frames:** {frame_count}
            """)
            
            # Process button for loaded video
            if st.button("Process Video", type="primary", use_container_width=True, key="process_displayed_video", disabled=st.session_state.get('is_processing', False)):
                self._process_video(video_path)
        else:
            st.error("Error reading video file. Check if the format is supported.")
    
    def _display_image_Info(self, image_path: str):
        """Display image information and process image."""
        try:
            image = cv2.imread(image_path)
            if image is not None:
                height, width, channels = image.shape
                
                # Image information
                st.info(f"""
                **Image Information:**
                - **Resolution:** {width}x{height}
                - **Channels:** {channels}
                - **Size:** {os.path.getsize(image_path) / 1024:.1f} KB
                """)
                
                # Show original image
                st.subheader("Original Image")
                st.image(image_path, caption="Loaded image", use_container_width=True)
                
                # Process button for loaded image
                if st.button("Analyze Image", type="primary", use_container_width=True, key="analyze_displayed_image", disabled=st.session_state.get('is_processing', False)):
                    self._process_image(image_path)
            else:
                st.error("Error reading image. Check if the format is supported.")
        except Exception as e:
            st.error(f"Error processing image: {e}")
    
    def _process_image(self, image_path: str):
        """Process the Uploaded image."""
        # Check if already processing to prevent duplicate execution
        if st.session_state.get('is_processing', False):
            st.warning("Processing already in progress...")
            return
            
        st.session_state.is_processing = True
        
        try:
            # Import image processor
            from src.image_processor import ImageProcessor
            
            # Create processor
            processor = ImageProcessor()
            
            # Update detector confidence threshold from session state
            processor.detector.confidence_threshold = st.session_state.confidence_threshold
            
            # Generate output path
            output_dir = Config.OUTPUT_DIR
            filename = os.path.splitext(os.path.basename(image_path))[0]
            output_path = os.path.join(output_dir, f"{filename}_annotated.jpg")
            
            # Progress bar
            progress_bar = st.progress(0)
            status_placeholder = st.empty()
            
            # Processing
            status_placeholder.markdown(
                '<div class="status-processing">Analyzing image...</div>',
                unsafe_allow_html=True
            )
            progress_bar.progress(25)
            
            # Process image
            results = processor.process_image(image_path, output_path)
            progress_bar.progress(75)
            
            # Save results
            processor.save_results(results, output_dir)
            progress_bar.progress(100)
            
            # Success message
            status_placeholder.markdown(
                '<div class="status-success">Analysis completed successfully!</div>',
                unsafe_allow_html=True
            )
            
            # Store results in session state
            st.session_state.image_results = results
            st.session_state.processing_complete = True
            
            # Results will be displayed by _display_results() function
            st.success("Processing completed! See results below.")
            
        except Exception as e:
            st.error(f"Error during processing: {str(e)}")
            print(f"Image processing Error: {e}")
        finally:
            # Always reset processing flag
            st.session_state.is_processing = False
    
    def _display_image_results(self, results: Dict[str, Any]):
        """Display image analysis results."""
        # Header with reset button
        col1, col2 = st.columns([3, 1])
        with col1:
            st.subheader("Image Analysis Results")
        with col2:
            if st.button("New Analysis", type="secondary", key="reset_image"):
                # Reset session state
                for key in ['processing_complete', 'results', 'output_path', 'image_results']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()
        
        # Key metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Total Vehicles",
                results['statistics']['total_vehicles']
            )
        
        with col2:
            st.metric(
                "Average Confidence",
                f"{results['statistics']['average_confidence']:.1%}"
            )
        
        with col3:
            detected_types = len(results['statistics']['vehicle_counts'])
            st.metric(
                "Detected Types",
                detected_types
            )
        
        # Vehicle counts by type
        if results['statistics']['vehicle_counts']:
            st.subheader("Count by Vehicle Type")
            
            # Create bar chart
            vehicle_df = pd.DataFrame(
                list(results['statistics']['vehicle_counts'].items()),
                columns=['Type', 'Quantity']
            )
            
            fig = px.bar(
                vehicle_df,
                x='Type',
                y='Quantity',
                title='Detected Vehicles by Type',
                color='Quantity',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        # Show images side by side
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Original Image")
            st.image(results['original_image'], channels="BGR", use_container_width=True)
        
        with col2:
            st.subheader("Detections Found")
            st.image(results['annotated_image'], channels="BGR", use_container_width=True)
        
        # Detection details
        if results['detections']:
            st.subheader("Detection Details")
            
            # Create DataFrame
            detections_data = []
            for det in results['detections']:
                detections_data.append({
                    'ID': det['id'],
                    'Type': det['vehicle_type'],
                    'Confidence': f"{det['confidence']:.1%}",
                    'X': int(det['bbox']['x']),
                    'Y': int(det['bbox']['y']),
                    'Width': int(det['bbox']['width']),
                    'Height': int(det['bbox']['height'])
                })
            
            df = pd.DataFrame(detections_data)
            st.dataframe(df, use_container_width=True)
        
        # Download buttons
        st.subheader("Downloads")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if results['output_path'] and os.path.exists(results['output_path']):
                with open(results['output_path'], 'rb') as f:
                    st.download_button(
                        "Download Annotated Image",
                        f.read(),
                        file_name=os.path.basename(results['output_path']),
                        mime="image/jpeg"
                    )
        
        with col2:
            # Generate JSON results for download
            json_results = results.copy()
            json_results.pop('annotated_image', None)
            json_results.pop('original_image', None)
            
            st.download_button(
                "Download JSON Results",
                json.dumps(json_results, indent=2, ensure_ascii=False),
                file_name=f"analysis_{time.strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    def _process_video(self, video_path: str):
        """Process the Uploaded video."""
        # Check if already processing to prevent duplicate execution
        if st.session_state.get('is_processing', False):
            st.warning("Processing already in progress...")
            return
            
        st.session_state.is_processing = True
        
        # Initialize processor
        try:
            self.processor = VideoProcessor(
                model_path=st.session_state.model_path,
                counting_lines=st.session_state.counting_lines
            )
            
            # Update detector confidence threshold
            self.processor.detector.confidence_threshold = st.session_state.confidence_threshold
            
        except Exception as e:
            st.error(f"Error initializing processor: {str(e)}")
            st.session_state.is_processing = False
            return
        
        # Create output path if saving is enabled
        output_path = None
        if st.session_state.save_output:
            output_path = os.path.join(Config.OUTPUT_DIR, f"processed_{int(time.time())}.mp4")
        
        # Processing status
        status_placeholder = st.empty()
        progress_bar = st.progress(0)
        
        try:
            status_placeholder.markdown(
                '<div class="status-processing">Processing video... This may take a few minutes.</div>',
                unsafe_allow_html=True
            )
            
            # Process video
            self.results = self.processor.process_video(
                input_path=video_path,
                output_path=output_path,
                display=False,
                save_video=st.session_state.save_output
            )
            
            # Update session state
            st.session_state.processing_complete = True
            st.session_state.results = self.results
            st.session_state.output_path = output_path
            
            status_placeholder.markdown(
                '<div class="status-success">Processing completed successfully!</div>',
                unsafe_allow_html=True
            )
            progress_bar.progress(100)
            
            # Auto-refresh to show results
            time.sleep(1)  # Reduced delay
            st.rerun()
            
        except Exception as e:
            status_placeholder.markdown(
                f'<div class="status-error">Error during processing: {str(e)}</div>',
                unsafe_allow_html=True
            )
            progress_bar.empty()
        finally:
            # Always reset processing flag
            st.session_state.is_processing = False
    
    def _display_results(self):
        """Display processing results."""
        # Check if there are video or image results
        video_results = st.session_state.get('results')
        image_results = st.session_state.get('image_results')
        
        if not video_results and not image_results:
            st.error("No results found.")
            return
        
        # Use image results if available, otherwise use video results
        if image_results:
            self._display_image_results(image_results)
        elif video_results:
            self._display_video_results_section(video_results)
    
    def _display_video_results_section(self, results):
        """Display video processing results."""
        # Header with reset button
        col1, col2 = st.columns([3, 1])
        with col1:
            st.subheader("Video Analysis Results")
        with col2:
            if st.button("New Analysis", type="secondary", key="reset_video_results"):
                # Reset session state
                for key in ['processing_complete', 'results', 'output_path', 'image_results']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()
        
        # Key metrics
        self._display_key_metrics(results)
        
        # Charts and visualizations
        self._display_charts(results)
        
        # Detailed statistics
        self._display_detailed_stats(results)
        
        # Download section
        self._display_download_section(results)
    
    def _display_key_metrics(self, results: Dict[str, Any]):
        """Display key metrics cards."""
        st.subheader("Main Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Vehicles",
                value=results.get('total_count', 0),
                help="Total number of vehicles counted"
            )
        
        with col2:
            processing_time = results.get('processing_stats', {}).get('processing_time', 0)
            st.metric(
                label="Processing Time",
                value=f"{processing_time:.1f}s",
                help="Total video processing time"
            )
        
        with col3:
            active_tracks = results.get('tracking_stats', {}).get('active_tracks', 0)
            st.metric(
                label="Active Trackings",
                value=active_tracks,
                help="Number of vehicles being tracked simultaneously"
            )
        
        with col4:
            fps = results.get('processing_stats', {}).get('fps', 0)
            st.metric(
                label="Processing FPS",
                value=f"{fps:.1f}",
                help="Frames processed per second"
            )
    
    def _display_charts(self, results: Dict[str, Any]):
        """Display charts and visualizations."""
        st.subheader("Visualizations")
        
        # Vehicle counts by line
        vehicle_counts = results.get('vehicle_counts', {})
        if vehicle_counts:
            col1, col2 = st.columns(2)
            
            with col1:
                # Bar chart of counts by line
                fig_bar = px.bar(
                    x=list(vehicle_counts.keys()),
                    y=list(vehicle_counts.values()),
                    title="Count by Line",
                    labels={'x': 'Counting Line', 'y': 'Number of Vehicles'},
                    color=list(vehicle_counts.values()),
                    color_continuous_scale='viridis'
                )
                fig_bar.update_layout(showlegend=False)
                st.plotly_chart(fig_bar, use_container_width=True)
            
            with col2:
                # Pie chart of distribution
                fig_pie = px.pie(
                    values=list(vehicle_counts.values()),
                    names=list(vehicle_counts.keys()),
                    title="Vehicle Distribution by Line"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
        
        # Crossing timeline
        crossing_history = results.get('crossing_history', [])
        if crossing_history:
            st.subheader("Crossing Timeline")
            
            # Create timeline data
            timeline_data = []
            for i, crossing in enumerate(crossing_history):
                timeline_data.append({
                    'Crossing': i + 1,
                    'Track_ID': crossing.get('track_id', 'Unknown'),
                    'Line': crossing.get('line_name', 'Unknown'),
                    'Vehicle_Class': crossing.get('vehicle_class', 'Unknown')
                })
            
            if timeline_data:
                df_timeline = pd.DataFrame(timeline_data)
                
                # Line chart showing cumulative crossings
                df_timeline['Cumulative'] = range(1, len(df_timeline) + 1)
                
                fig_timeline = px.line(
                    df_timeline,
                    x='Crossing',
                    y='Cumulative',
                    title='Cumulative Crossings Over Time',
                    labels={'Crossing': 'Crossing Number', 'Cumulative': 'Cumulative Total'}
                )
                st.plotly_chart(fig_timeline, use_container_width=True)
                
                # Vehicle class distribution
                if 'Vehicle_Class' in df_timeline.columns:
                    class_counts = df_timeline['Vehicle_Class'].value_counts()
                    fig_class = px.bar(
                        x=class_counts.index,
                        y=class_counts.values,
                        title="Distribution by Vehicle Type",
                        labels={'x': 'Vehicle Type', 'y': 'Quantity'}
                    )
                    st.plotly_chart(fig_class, use_container_width=True)
    
    def _display_detailed_stats(self, results: Dict[str, Any]):
        """Display detailed statistics."""
        st.subheader("Detailed Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Processing Statistics:**")
            processing_stats = results.get('processing_stats', {})
            
            stats_data = {
                'Metric': [
                    'Total Frames',
                    'Processed Frames',
                    'Processing Time (s)',
                    'Processing FPS',
                    'Real Time Factor'
                ],
                'Value': [
                    str(processing_stats.get('total_frames', 0)),
                    str(processing_stats.get('processed_frames', 0)),
                    f"{processing_stats.get('processing_time', 0):.2f}s",
                    f"{processing_stats.get('fps', 0):.2f}",
                    f"{results.get('real_time_factor', 0):.2f}x"
                ]
            }
            
            df_stats = create_safe_dataframe(stats_data)
            st.table(df_stats)
        
        with col2:
            st.write("**Tracking Statistics:**")
            tracking_stats = results.get('tracking_stats', {})
            
            track_data = {
                'Metric': [
                    'Total Tracks',
                    'Active Tracks',
                    'Average Track Length',
                    'Crossing Events'
                ],
                'Value': [
                    str(tracking_stats.get('total_tracks', 0)),
                    str(tracking_stats.get('active_tracks', 0)),
                    f"{tracking_stats.get('average_track_length', 0):.1f}",
                    str(len(results.get('crossing_history', [])))
                ]
            }
            
            df_track = create_safe_dataframe(track_data)
            st.table(df_track)
    
    def _display_download_section(self, results: Dict[str, Any]):
        """Display download section."""
        st.subheader("Downloads")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Download results as JSON
            results_json = json.dumps(results, indent=2, default=str)
            st.download_button(
                label="Download Results (JSON)",
                data=results_json,
                file_name=f"vehicle_analysis_{int(time.time())}.json",
                mime="application/json",
                help="Download all analysis results in JSON format"
            )
        
        with col2:
            # Download processed video if available
            # Check both results dictionary and session_state for output_path
            output_path = results.get('output_path') or st.session_state.get('output_path')
            
            if output_path and os.path.exists(output_path):
                # Get the correct file extension from the actual file
                file_extension = os.path.splitext(output_path)[1]
                mime_type = "video/mp4" if file_extension.lower() == ".mp4" else "video/avi"
                
                with open(output_path, 'rb') as video_file:
                    st.download_button(
                        label="Download Processed Video",
                        data=video_file.read(),
                        file_name=f"processed_video_{int(time.time())}{file_extension}",
                        mime=mime_type,
                        help="Download video with tracking annotations"
                    )
            else:
                st.info("No processed video available for download. Make sure 'Save output video' is enabled during processing.")


def main():
    """Main function to run the dashboard."""
    dashboard = VehicleTrackingdashboard()
    dashboard.run()


if __name__ == "__main__":
    main()
