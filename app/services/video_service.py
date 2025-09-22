import ffmpeg
import os
from pathlib import Path
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)

class VideoService:
    def __init__(self):
        self.uploads_dir = Path("uploads")
        self.downloads_dir = Path("downloads")
        self.downloads_dir.mkdir(exist_ok=True)
        
    def get_video_info(self, video_path: str) -> Dict:
        """Get video metadata using ffmpeg"""
        try:
            probe = ffmpeg.probe(video_path)
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
            
            info = {
                'duration': float(probe['format'].get('duration', 0)),
                'size': int(probe['format'].get('size', 0)),
                'bitrate': int(probe['format'].get('bit_rate', 0)),
                'format': probe['format'].get('format_name', 'unknown'),
                'video': {
                    'width': video_stream.get('width') if video_stream else None,
                    'height': video_stream.get('height') if video_stream else None,
                    'codec': video_stream.get('codec_name') if video_stream else None,
                    'fps': eval(video_stream.get('r_frame_rate', '0/1')) if video_stream and video_stream.get('r_frame_rate') else None
                },
                'audio': {
                    'codec': audio_stream.get('codec_name') if audio_stream else None,
                    'sample_rate': audio_stream.get('sample_rate') if audio_stream else None,
                    'channels': audio_stream.get('channels') if audio_stream else None
                }
            }
            
            return info
            
        except Exception as e:
            logger.error(f"Failed to get video info: {e}")
            raise Exception(f"Video bilgisi alınamadı: {e}")
    
    def merge_video_audio(self, video_path: str, audio_path: str, output_path: str) -> bool:
        """Merge video and audio tracks"""
        try:
            video_input = ffmpeg.input(video_path)
            audio_input = ffmpeg.input(audio_path)
            
            # Merge video and audio
            (
                ffmpeg
                .output(
                    video_input,
                    audio_input,
                    output_path,
                    vcodec='libx264',
                    acodec='aac',
                    video_bitrate='2000k',
                    audio_bitrate='128k',
                    strict='experimental'
                )
                .run(overwrite_output=True, quiet=True)
            )
            
            logger.info(f"Video and audio merged: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to merge video and audio: {e}")
            return False
    
    def replace_audio_track(self, video_path: str, new_audio_path: str, output_path: str) -> bool:
        """Replace original audio track with new Turkish audio"""
        try:
            logger.info(f"Replacing audio track: {video_path} + {new_audio_path} -> {output_path}")
            
            # Check if input files exist
            if not os.path.exists(video_path):
                logger.error(f"Video file not found: {video_path}")
                return False
            if not os.path.exists(new_audio_path):
                logger.error(f"Audio file not found: {new_audio_path}")
                logger.error("This means the TTS (text-to-speech) process failed to create the audio file")
                return False
                
            # Log file sizes for debugging
            video_size = os.path.getsize(video_path)
            audio_size = os.path.getsize(new_audio_path)
            logger.info(f"Input files found - Video: {video_size} bytes, Audio: {audio_size} bytes")
                
            # First try simple method - direct command approach
            try:
                import subprocess
                
                # Normalize paths for cross-platform compatibility
                norm_video_path = os.path.normpath(video_path)
                norm_audio_path = os.path.normpath(new_audio_path)
                norm_output_path = os.path.normpath(output_path)
                
                cmd = [
                    'ffmpeg', '-y',  # -y for overwrite
                    '-i', norm_video_path,
                    '-i', norm_audio_path,
                    '-c:v', 'copy',  # Copy video stream
                    '-c:a', 'aac',   # Encode audio to AAC
                    '-b:a', '128k',  # Audio bitrate
                    '-map', '0:v:0', # Map video from first input
                    '-map', '1:a:0', # Map audio from second input
                    '-shortest',     # End when shortest stream ends
                    norm_output_path
                ]
                
                logger.info(f"Running FFmpeg command: {' '.join(cmd)}")
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                
                if result.returncode == 0:
                    # Double-check that output file was actually created
                    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                        logger.info(f"Audio track replaced successfully: {output_path}")
                        return True
                    else:
                        logger.error(f"FFmpeg returned success but output file not created: {output_path}")
                else:
                    logger.error(f"FFmpeg failed with return code {result.returncode}")
                    logger.error(f"FFmpeg stdout: {result.stdout}")
                    logger.error(f"FFmpeg stderr: {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                logger.error("FFmpeg command timed out after 5 minutes")
            except Exception as subprocess_error:
                logger.error(f"Subprocess error: {subprocess_error}")
            
            # Fallback to ffmpeg-python library
            logger.info("Trying fallback method with ffmpeg-python library")
            video_input = ffmpeg.input(norm_video_path)
            audio_input = ffmpeg.input(norm_audio_path)
            
            (
                ffmpeg
                .output(
                    video_input.video,
                    audio_input.audio,
                    norm_output_path,
                    vcodec='copy',
                    acodec='aac',
                    audio_bitrate='128k',
                    shortest=None
                )
                .run(overwrite_output=True, capture_stdout=True, capture_stderr=True)
            )
            
            # Check if output file was created
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                logger.info(f"Audio track replaced with fallback method: {output_path}")
                return True
            else:
                logger.error(f"Fallback method failed - output file not created: {output_path}")
                return False
            
        except Exception as e:
            import traceback
            logger.error(f"Failed to replace audio track: {e}")
            logger.error(f"Full traceback: {traceback.format_exc()}")
            return False
    
    def adjust_video_volume(self, video_path: str, output_path: str, volume: float = 0.3) -> bool:
        """Reduce original video volume for background audio"""
        try:
            video_input = ffmpeg.input(video_path)
            
            (
                ffmpeg
                .output(
                    video_input,
                    output_path,
                    vcodec='copy',
                    acodec='aac',
                    audio_bitrate='128k',
                    filter_complex=f'[0:a]volume={volume}[a]'
                )
                .run(overwrite_output=True, quiet=True)
            )
            
            logger.info(f"Video volume adjusted: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to adjust video volume: {e}")
            return False
    
    def mix_audio_tracks(self, original_video_path: str, turkish_audio_path: str, output_path: str, 
                        background_volume: float = 0.2, turkish_volume: float = 1.0) -> bool:
        """Mix original background audio with Turkish dubbing"""
        try:
            video_input = ffmpeg.input(original_video_path)
            turkish_audio_input = ffmpeg.input(turkish_audio_path)
            
            # Mix audio tracks with different volumes
            filter_complex = [
                f'[0:a]volume={background_volume}[bg]',
                f'[1:a]volume={turkish_volume}[tr]',
                '[bg][tr]amix=inputs=2:duration=longest[mixed]'
            ]
            
            (
                ffmpeg
                .output(
                    video_input.video,
                    output_path,
                    vcodec='copy',
                    acodec='aac',
                    audio_bitrate='192k',
                    filter_complex=','.join(filter_complex)
                )
                .global_args('-map', '0:v:0', '-map', '[mixed]')
                .run(overwrite_output=True, quiet=True)
            )
            
            logger.info(f"Audio tracks mixed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to mix audio tracks: {e}")
            return False
    
    def create_preview(self, video_path: str, output_path: str, duration: int = 10) -> bool:
        """Create a short preview of the video"""
        try:
            (
                ffmpeg
                .input(video_path, ss=0, t=duration)
                .output(
                    output_path,
                    vcodec='libx264',
                    acodec='aac',
                    video_bitrate='1000k',
                    audio_bitrate='64k'
                )
                .run(overwrite_output=True, quiet=True)
            )
            
            logger.info(f"Preview created: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create preview: {e}")
            return False
    
    def optimize_video(self, video_path: str, output_path: str, quality: str = 'medium') -> bool:
        """Optimize video for web streaming"""
        try:
            bitrate_map = {
                'low': {'video': '800k', 'audio': '64k'},
                'medium': {'video': '1500k', 'audio': '96k'},
                'high': {'video': '2500k', 'audio': '128k'}
            }
            
            bitrate = bitrate_map.get(quality, bitrate_map['medium'])
            
            (
                ffmpeg
                .input(video_path)
                .output(
                    output_path,
                    vcodec='libx264',
                    acodec='aac',
                    video_bitrate=bitrate['video'],
                    audio_bitrate=bitrate['audio'],
                    movflags='faststart'  # Web optimization
                )
                .run(overwrite_output=True, quiet=True)
            )
            
            logger.info(f"Video optimized: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to optimize video: {e}")
            return False
    
    def extract_thumbnail(self, video_path: str, output_path: str, timestamp: str = '00:00:01') -> bool:
        """Extract thumbnail from video"""
        try:
            (
                ffmpeg
                .input(video_path, ss=timestamp)
                .output(output_path, vframes=1, format='image2', vcodec='mjpeg')
                .run(overwrite_output=True, quiet=True)
            )
            
            logger.info(f"Thumbnail extracted: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to extract thumbnail: {e}")
            return False
    
    def cleanup_temp_files(self, *file_paths: str):
        """Clean up temporary files"""
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"Cleaned up: {file_path}")
            except Exception as e:
                logger.error(f"Failed to cleanup {file_path}: {e}")