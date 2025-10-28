"""
Utility for solving AV1 and other video codec issues.
"""
import cv2
import subprocess
import os
import logging
from typing import Optional


class VideoCodecHandler:
    """
    Class to handle video codec issues, especially AV1.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
        self.preferred_codec = 'libx264'  # H.264 - mais compatível
    
    def check_video_compatibility(self, video_path: str) -> bool:
        """
        Checks if the video is compatible with OpenCV.
        
        Args:
            video_path: Path to the video file.
            
        Returns:
            True if compatible, False otherwise.
        """
        try:
            cap = cv2.VideoCapture(video_path)
            
            # Try to read the first frame
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                self.logger.info(f"Video {video_path} is compatible")
                return True
            else:
                self.logger.warning(f"Video {video_path} has compatibility issues")
                return False
                
        except Exception as e:
            self.logger.error(f"Error verifying compatibility: {e}")
            return False
    
    def convert_to_compatible_format(self, input_path: str, 
                                   output_path: Optional[str] = None) -> Optional[str]:
        """
        Converts video to compatible format (H.264).
        
        Args:
            input_path: Path of the original video.
            output_path: Output path (optional).
            
        Returns:
            Path of the converted video or None if failed.
        """
        if output_path is None:
            # Create temporary file
            name, ext = os.path.splitext(input_path)
            output_path = f"{name}_converted.mp4"
        
        try:
            # FFmpeg command for conversion
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-c:v', self.preferred_codec,  # H.264 video codec
                '-c:a', 'aac',                 # AAC audio codec
                '-y',                          # Overwrite existing file
                output_path
            ]
            
            self.logger.info(f"Converting {input_path} to {output_path}")
            
            # Execute conversion
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5 minutes timeout
            )
            
            if result.returncode == 0:
                self.logger.info("Conversion completed successfully")
                return output_path
            else:
                self.logger.error(f"Error in conversion: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            self.logger.error("Conversion timed out")
            return None
        except FileNotFoundError:
            self.logger.error("FFmpeg not found. Install with: sudo apt install ffmpeg")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error in conversion: {e}")
            return None
    
    def get_video_info_safe(self, video_path: str) -> dict:
        """
        Gets video information safely.
        
        Args:
            video_path: Path to the video.
            
        Returns:
            Dictionary with video information.
        """
        info = {
            'fps': 0,
            'frame_count': 0,
            'width': 0,
            'height': 0,
            'duration': 0,
            'codec': 'unknown',
            'compatible': False
        }
        
        try:
            # Try with OpenCV first
            cap = cv2.VideoCapture(video_path)
            
            if cap.isOpened():
                fps = cap.get(cv2.CAP_PROP_FPS)
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                
                info.update({
                    'fps': fps,
                    'frame_count': frame_count,
                    'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                })
                
                if fps > 0:
                    info['duration'] = frame_count / fps
                
                # Test if it can read a frame
                ret, _ = cap.read()
                info['compatible'] = ret
                
            cap.release()
            
            # If OpenCV failed, try with FFprobe
            if not info['compatible']:
                info = self._get_video_info_ffprobe(video_path, info)
            
        except Exception as e:
            self.logger.error(f"Error getting video information: {e}")
        
        return info
    
    def _get_video_info_ffprobe(self, video_path: str, default_info: dict) -> dict:
        """
        Uses FFprobe to get video information.
        
        Args:
            video_path: Path to the video.
            default_info: Default information.
            
        Returns:
            Updated video information.
        """
        try:
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                import json
                data = json.loads(result.stdout)
                
                # Look for video stream
                for stream in data.get('streams', []):
                    if stream.get('codec_type') == 'video':
                        default_info.update({
                            'fps': float(eval(stream.get('r_frame_rate', '0/1'))),
                            'width': int(stream.get('width', 0)),
                            'height': int(stream.get('height', 0)),
                            'codec': stream.get('codec_name', 'unknown')
                        })
                        break
                
                # Duration from format
                format_info = data.get('format', {})
                duration = float(format_info.get('duration', 0))
                if duration > 0:
                    default_info['duration'] = duration
                    if default_info['fps'] > 0:
                        default_info['frame_count'] = int(duration * default_info['fps'])
                
        except Exception as e:
            self.logger.error(f"Error using FFprobe: {e}")
        
        return default_info
    
    def auto_fix_video(self, video_path: str) -> str:
        """
        Attempts to automatically fix video issues.
        
        Args:
            video_path: Path to the original video.
            
        Returns:
            Path to the fixed video (may be the original if no fix was needed).
        """
        # Check if the video is already compatible
        if self.check_video_compatibility(video_path):
            return video_path
        
        self.logger.info(f"Video {video_path} needs conversion")
        
        # Try conversion
        fixed_path = self.convert_to_compatible_format(video_path)
        
        if fixed_path and self.check_video_compatibility(fixed_path):
            return fixed_path
        else:
            self.logger.error("Could not fix the video")
            return video_path  # Return original even if it didn't work


def fix_av1_video(video_path: str) -> str:
    """
    Utility function to fix AV1 videos.
    
    Args:
        video_path: Path to the video.
        
    Returns:
        Path to the fixed video.
    """
    handler = VideoCodecHandler()
    return handler.auto_fix_video(video_path)


def get_safe_video_info(video_path: str) -> dict:
    """
    Utility function to safely get video information.
    
    Args:
        video_path: Path to the video.
        
    Returns:
        Video information.
    """
    handler = VideoCodecHandler()
    return handler.get_video_info_safe(video_path)
