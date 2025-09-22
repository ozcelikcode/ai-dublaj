import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
import logging
import ffmpeg

logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self):
        self.target_fps = 25
        self.min_resolution = (480, 360)  # width, height
    
    def get_video_info(self, video_path: str) -> dict:
        """Get video information using opencv and ffmpeg"""
        try:
            # Get basic info with OpenCV
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0
            cap.release()
            
            # Get detailed info with ffmpeg
            probe = ffmpeg.probe(video_path)
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
            
            return {
                'fps': fps,
                'frame_count': frame_count,
                'width': width,
                'height': height,
                'duration': duration,
                'has_audio': audio_stream is not None,
                'video_codec': video_stream.get('codec_name', 'unknown') if video_stream else None,
                'audio_codec': audio_stream.get('codec_name', 'unknown') if audio_stream else None,
                'bitrate': int(probe['format'].get('bit_rate', 0))
            }
            
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            return {}
    
    def standardize_video(self, input_path: str, output_path: str) -> bool:
        """
        Standardize video to 25fps and minimum resolution
        """
        try:
            video_info = self.get_video_info(input_path)
            
            if not video_info:
                return False
            
            width, height = video_info['width'], video_info['height']
            fps = video_info['fps']
            
            # Check if we need to upscale
            scale_filter = ""
            if width < self.min_resolution[0] or height < self.min_resolution[1]:
                # Calculate scale to maintain aspect ratio
                scale_w = max(self.min_resolution[0], width)
                scale_h = max(self.min_resolution[1], height)
                
                # Maintain aspect ratio
                aspect_ratio = width / height
                if scale_w / scale_h > aspect_ratio:
                    scale_w = int(scale_h * aspect_ratio)
                else:
                    scale_h = int(scale_w / aspect_ratio)
                
                # Ensure dimensions are even (required for some codecs)
                scale_w = scale_w + (scale_w % 2)
                scale_h = scale_h + (scale_h % 2)
                
                scale_filter = f"scale={scale_w}:{scale_h}"
            
            # Build filter chain
            filters = []
            
            # Add fps filter if needed
            if abs(fps - self.target_fps) > 0.1:
                filters.append(f"fps={self.target_fps}")
            
            # Add scale filter if needed
            if scale_filter:
                filters.append(scale_filter)
            
            # Build ffmpeg command
            input_stream = ffmpeg.input(input_path)
            
            if filters:
                video = input_stream.video.filter(','.join(filters))
            else:
                video = input_stream.video
            
            audio = input_stream.audio
            
            # Output with good quality settings
            output = ffmpeg.output(
                video, audio, output_path,
                vcodec='libx264',
                acodec='aac',
                video_bitrate='2M',
                audio_bitrate='128k',
                preset='medium',
                crf=20
            )
            
            # Overwrite output file
            output = ffmpeg.overwrite_output(output)
            
            # Run ffmpeg
            ffmpeg.run(output, capture_stdout=True, capture_stderr=True)
            
            logger.info(f"Video standardized: {input_path} -> {output_path}")
            return True
            
        except ffmpeg.Error as e:
            logger.error(f"Video standardization failed for {input_path}.")
            logger.error(f"FFmpeg stderr: {e.stderr.decode()}")
            return False
        except Exception as e:
            logger.error(f"An unexpected error occurred during video standardization: {e}")
            return False
    
    def extract_audio(self, video_path: str, audio_path: str, 
                     sample_rate: int = 16000) -> bool:
        """Extract audio from video with specified sample rate"""
        try:
            (
                ffmpeg
                .input(video_path)
                .output(audio_path, acodec='pcm_s16le', ac=1, ar=sample_rate)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Audio extracted: {video_path} -> {audio_path}")
            return True
            
        except Exception as e:
            logger.error(f"Audio extraction failed: {e}")
            return False
    
    def combine_video_audio(self, video_path: str, audio_path: str, 
                          output_path: str) -> bool:
        """Combine video and audio files"""
        try:
            video_input = ffmpeg.input(video_path)
            audio_input = ffmpeg.input(audio_path)
            
            (
                ffmpeg
                .output(video_input, audio_input, output_path, 
                       vcodec='copy', acodec='aac', shortest=None)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Video and audio combined: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Video-audio combination failed: {e}")
            return False
    
    def resize_video(self, input_path: str, output_path: str, 
                    width: int, height: int) -> bool:
        """Resize video to specific dimensions"""
        try:
            # Ensure dimensions are even
            width = width + (width % 2)
            height = height + (height % 2)
            
            (
                ffmpeg
                .input(input_path)
                .filter('scale', width, height)
                .output(output_path, vcodec='libx264', crf=20)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Video resized to {width}x{height}: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Video resize failed: {e}")
            return False
    
    def get_frame_at_time(self, video_path: str, timestamp: float) -> Optional[np.ndarray]:
        """Extract a single frame at specific timestamp"""
        try:
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_number = int(timestamp * fps)
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                return frame
            else:
                return None
                
        except Exception as e:
            logger.error(f"Frame extraction failed: {e}")
            return None
    
    def count_frames(self, video_path: str) -> int:
        """Count total frames in video"""
        try:
            cap = cv2.VideoCapture(video_path)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            return frame_count
            
        except Exception as e:
            logger.error(f"Frame counting failed: {e}")
            return 0