import os
import sys
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Dict
import logging
import cv2
import numpy as np

logger = logging.getLogger(__name__)

class RealWav2Lip:
    """
    Real Wav2Lip integration using the official repository
    """
    def __init__(self):
        self.wav2lip_path = Path("Wav2Lip")
        self.checkpoint_path = self.wav2lip_path / "checkpoints" / "Wav2Lip" / "wav2lip_gan.pth"
        self.face_detection_path = self.wav2lip_path / "face_detection" / "detection" / "sfd" / "s3fd.pth"
        
        # Check if models exist
        self.models_ready = self._check_models()
        
        logger.info(f"Real Wav2Lip initialized. Models ready: {self.models_ready}")
    
    def _check_models(self) -> bool:
        """Check if required models are available"""
        try:
            models_exist = (
                self.checkpoint_path.exists() and
                self.face_detection_path.exists() and
                self.wav2lip_path.exists()
            )
            
            if models_exist:
                logger.info("All Wav2Lip models found")
                return True
            else:
                logger.warning("Wav2Lip models not found")
                logger.warning(f"Checkpoint: {self.checkpoint_path.exists()}")
                logger.warning(f"Face detection: {self.face_detection_path.exists()}")
                logger.warning(f"Wav2Lip dir: {self.wav2lip_path.exists()}")
                return False
                
        except Exception as e:
            logger.error(f"Error checking models: {e}")
            return False
    
    def process_video(self, video_path: str, audio_path: str, 
                     output_path: str) -> Dict:
        """
        Process video with real Wav2Lip
        """
        result = {
            'success': False,
            'output_path': None,
            'error_message': None,
            'processing_time': 0
        }
        
        try:
            if not self.models_ready:
                result['error_message'] = "Wav2Lip models not available"
                return result
            
            # Check if input files exist
            if not os.path.exists(video_path):
                result['error_message'] = f"Video file not found: {video_path}"
                return result
                
            if not os.path.exists(audio_path):
                result['error_message'] = f"Audio file not found: {audio_path}"
                return result
            
            import time
            start_time = time.time()
            
            logger.info("Starting Real Wav2Lip processing...")
            logger.info(f"Video: {video_path}")
            logger.info(f"Audio: {audio_path}")
            logger.info(f"Output: {output_path}")
            
            # Prepare command
            cmd = [
                sys.executable,
                str(self.wav2lip_path / "inference.py"),
                "--checkpoint_path", str(self.checkpoint_path),
                "--face", video_path,
                "--audio", audio_path,
                "--outfile", output_path
            ]
            
            # Add additional parameters for better quality
            cmd.extend([
                "--resize_factor", "1",
                "--rotate", "0",
                "--crop", "0,0,0,0",
                "--box", "-1,-1,-1,-1",
                "--fps", "25",
                "--nosmooth"  # Disable smoothing for more precise lip sync
            ])
            
            logger.info(f"Running command: {' '.join(cmd)}")
            
            # Change to Wav2Lip directory for execution
            original_cwd = os.getcwd()
            os.chdir(self.wav2lip_path)
            
            try:
                # Run Wav2Lip inference
                result_proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    check=False,
                    cwd=str(self.wav2lip_path),
                    timeout=300  # 5 minutes timeout
                )
                
                # Restore working directory
                os.chdir(original_cwd)
                
                # Check results
                if result_proc.returncode == 0:
                    if os.path.exists(output_path):
                        result['success'] = True
                        result['output_path'] = output_path
                        result['processing_time'] = time.time() - start_time
                        logger.info(f"Wav2Lip completed successfully in {result['processing_time']:.2f}s")
                    else:
                        result['error_message'] = "Output file was not created"
                        logger.error("Wav2Lip completed but output file missing")
                else:
                    result['error_message'] = f"Wav2Lip failed with return code {result_proc.returncode}: {result_proc.stderr}"
                    logger.error(f"Wav2Lip error: {result_proc.stderr}")
                    
                # Log output for debugging
                if result_proc.stdout:
                    logger.info(f"Wav2Lip stdout: {result_proc.stdout}")
                if result_proc.stderr:
                    logger.warning(f"Wav2Lip stderr: {result_proc.stderr}")
                
            except subprocess.TimeoutExpired:
                os.chdir(original_cwd)  # Ensure we restore cwd
                result['error_message'] = "Wav2Lip processing timed out after 5 minutes"
                logger.error("Wav2Lip processing timed out")
            except Exception as e:
                os.chdir(original_cwd)  # Ensure we restore cwd
                raise e
                
        except Exception as e:
            result['error_message'] = str(e)
            logger.error(f"Wav2Lip processing error: {e}")
            
        return result
    
    def test_wav2lip(self) -> bool:
        """
        Test Wav2Lip with sample files
        """
        try:
            if not self.models_ready:
                logger.warning("Cannot test - models not ready")
                return False
            
            # Check if test files exist
            test_audio = self.wav2lip_path / "checkpoints" / "Wav2Lip" / "test.wav"
            
            if not test_audio.exists():
                logger.warning("Test audio file not found")
                return False
            
            # Create a simple test video (1 second, single color frame with face-like region)
            test_video_path = "test_face_video.mp4"
            success = self._create_test_video(test_video_path)
            
            if not success:
                logger.warning("Could not create test video")
                return False
            
            # Run test
            output_path = "test_output.mp4"
            result = self.process_video(test_video_path, str(test_audio), output_path)
            
            # Cleanup
            for path in [test_video_path, output_path]:
                if os.path.exists(path):
                    os.remove(path)
            
            if result['success']:
                logger.info("Wav2Lip test successful!")
                return True
            else:
                logger.warning(f"Wav2Lip test failed: {result['error_message']}")
                return False
                
        except Exception as e:
            logger.error(f"Wav2Lip test error: {e}")
            return False
    
    def _create_test_video(self, output_path: str, duration: float = 1.0) -> bool:
        """Create a simple test video with a face-like region"""
        try:
            # Create a simple face-like image (for testing only)
            height, width = 480, 640
            fps = 25
            frames = int(fps * duration)
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            for i in range(frames):
                # Create a frame with a simple face-like shape
                frame = np.ones((height, width, 3), dtype=np.uint8) * 128
                
                # Add a circle for face
                center = (width // 2, height // 2)
                radius = min(width, height) // 4
                cv2.circle(frame, center, radius, (200, 180, 160), -1)
                
                # Add eyes
                eye_y = center[1] - radius // 3
                left_eye = (center[0] - radius // 3, eye_y)
                right_eye = (center[0] + radius // 3, eye_y)
                cv2.circle(frame, left_eye, radius // 8, (0, 0, 0), -1)
                cv2.circle(frame, right_eye, radius // 8, (0, 0, 0), -1)
                
                # Add mouth (changing shape for animation)
                mouth_y = center[1] + radius // 3
                mouth_center = (center[0], mouth_y)
                mouth_width = radius // 4 + i % 10  # Simple animation
                cv2.ellipse(frame, mouth_center, (mouth_width, radius // 8), 
                           0, 0, 180, (0, 0, 0), -1)
                
                out.write(frame)
            
            out.release()
            logger.info(f"Test video created: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Test video creation failed: {e}")
            return False
    
    def get_model_info(self) -> Dict:
        """Get information about loaded models"""
        info = {
            'wav2lip_available': self.models_ready,
            'checkpoint_path': str(self.checkpoint_path),
            'face_detection_path': str(self.face_detection_path),
            'checkpoint_size': 0,
            'face_detection_size': 0
        }
        
        try:
            if self.checkpoint_path.exists():
                info['checkpoint_size'] = self.checkpoint_path.stat().st_size
            if self.face_detection_path.exists():
                info['face_detection_size'] = self.face_detection_path.stat().st_size
        except Exception as e:
            logger.warning(f"Error getting model info: {e}")
        
        return info
    
    def preprocess_video_for_wav2lip(self, input_path: str, output_path: str,
                                   target_fps: int = 25) -> bool:
        """
        Preprocess video to optimize for Wav2Lip
        - Convert to 25fps
        - Ensure proper codec
        - Crop/resize if needed
        """
        try:
            import ffmpeg
            
            # Get video info
            probe = ffmpeg.probe(input_path)
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            
            if not video_stream:
                logger.error("No video stream found")
                return False
            
            current_fps = eval(video_stream.get('r_frame_rate', '25/1'))
            width = int(video_stream.get('width', 0))
            height = int(video_stream.get('height', 0))
            
            logger.info(f"Input video: {width}x{height}, {current_fps}fps")
            
            # Build ffmpeg command
            input_stream = ffmpeg.input(input_path)
            
            # Apply filters
            video = input_stream.video
            
            # Set fps if different
            if abs(current_fps - target_fps) > 0.1:
                video = video.filter('fps', target_fps)
            
            # Ensure even dimensions (required for some codecs)
            if width % 2 != 0 or height % 2 != 0:
                new_width = width + (width % 2)
                new_height = height + (height % 2)
                video = video.filter('scale', new_width, new_height)
            
            # Output with good settings for Wav2Lip
            output = ffmpeg.output(
                video, 
                output_path,
                vcodec='libx264',
                preset='medium',
                crf=23,
                pix_fmt='yuv420p'
            )
            
            # Run ffmpeg
            ffmpeg.run(output, overwrite_output=True, capture_stdout=True, capture_stderr=True)
            
            logger.info(f"Video preprocessed for Wav2Lip: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Video preprocessing failed: {e}")
            return False