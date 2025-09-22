import os
import tempfile
import logging
from pathlib import Path
from typing import List, Dict, Optional
import subprocess
import json

logger = logging.getLogger(__name__)

class WhisperService:
    def __init__(self):
        self.temp_dir = Path("uploads/whisper_temp")
        self.temp_dir.mkdir(exist_ok=True)
        logger.info("Whisper service initialized")
    
    def extract_audio_from_video(self, video_path: str, output_audio_path: str) -> bool:
        """Extract audio from video using FFmpeg"""
        try:
            cmd = [
                'ffmpeg', '-y',
                '-i', video_path,
                '-vn',  # No video
                '-acodec', 'pcm_s16le',  # WAV format
                '-ar', '16000',  # 16kHz sample rate for Whisper
                '-ac', '1',  # Mono
                output_audio_path
            ]
            
            logger.info(f"Extracting audio: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.info(f"Audio extracted successfully: {output_audio_path}")
                return True
            else:
                logger.error(f"Audio extraction failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Audio extraction error: {e}")
            return False
    
    def transcribe_audio_with_whisper(self, audio_path: str) -> Optional[List[Dict]]:
        """Transcribe audio using OpenAI Whisper Python API with timestamps"""
        try:
            import whisper
            
            logger.info(f"Loading Whisper model: base")
            model = whisper.load_model("base")
            
            logger.info(f"Transcribing audio: {audio_path}")
            result = model.transcribe(
                audio_path,
                language='en',  # Force English
                word_timestamps=True,  # Get word-level timestamps
                verbose=False
            )
            
            if not result or 'segments' not in result:
                logger.error("Whisper returned no segments")
                return None
            
            # Convert Whisper segments to subtitle format with precise timing
            subtitle_entries = []
            for i, segment in enumerate(result['segments']):
                entry = {
                    'index': i + 1,
                    'start_time': segment.get('start', 0),
                    'end_time': segment.get('end', 0),
                    'duration': segment.get('end', 0) - segment.get('start', 0),
                    'text': segment.get('text', '').strip()
                }
                
                # Filter out very short segments or empty text
                if entry['duration'] > 0.1 and entry['text']:  # Reduced minimum duration to 0.1 seconds
                    subtitle_entries.append(entry)
            
            logger.info(f"Whisper transcribed {len(subtitle_entries)} segments")
            return subtitle_entries
            
        except ImportError:
            logger.error("Whisper not installed. Run: pip install openai-whisper")
            return None
        except Exception as e:
            logger.error(f"Whisper transcription error: {e}")
            return None
    
    def transcribe_video(self, video_path: str) -> Optional[List[Dict]]:
        """Full pipeline: Extract audio from video and transcribe with Whisper"""
        try:
            logger.info(f"Starting video transcription: {video_path}")
            
            # Generate temp audio file path
            video_filename = Path(video_path).stem
            audio_path = self.temp_dir / f"{video_filename}_audio.wav"
            
            # Step 1: Extract audio from video
            if not self.extract_audio_from_video(video_path, str(audio_path)):
                return None
            
            # Step 2: Transcribe with Whisper
            subtitle_entries = self.transcribe_audio_with_whisper(str(audio_path))
            
            # Cleanup temp audio file
            if audio_path.exists():
                audio_path.unlink()
            
            if subtitle_entries:
                logger.info(f"Video transcription completed: {len(subtitle_entries)} entries")
                return subtitle_entries
            else:
                logger.error("Video transcription failed")
                return None
                
        except Exception as e:
            logger.error(f"Video transcription error: {e}")
            return None
    
    def is_whisper_available(self) -> bool:
        """Check if Whisper is installed and available"""
        try:
            import whisper
            return True
        except ImportError:
            return False
    
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        try:
            for file in self.temp_dir.glob("*"):
                if file.is_file():
                    file.unlink()
            logger.info("Whisper temp files cleaned up")
        except Exception as e:
            logger.error(f"Whisper cleanup error: {e}")