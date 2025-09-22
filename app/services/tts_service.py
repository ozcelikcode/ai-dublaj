import asyncio
import os
import tempfile
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import logging
from gtts import gTTS
import ffmpeg
import numpy as np
import threading
import concurrent.futures

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        self.temp_dir = Path("uploads/tts")
        self.temp_dir.mkdir(exist_ok=True)
        
        # Single voice option for simplicity
        self.default_voice = "Google Turkish TTS"
        logger.info("Google TTS service initialized")
    
    def _text_to_speech_sync(self, text: str, output_path: str) -> bool:
        """Synchronous TTS conversion using Google TTS"""
        try:
            # Create gTTS object with Turkish language
            tts = gTTS(text=text, lang='tr', slow=False)
            
            # Save to file
            tts.save(output_path)
            
            # Verify the file was created
            if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:  # At least 1KB
                logger.info(f"TTS audio saved: {output_path} ({os.path.getsize(output_path)} bytes)")
                return True
            else:
                logger.error(f"TTS file not created or too small: {output_path}")
                return False
                
        except Exception as e:
            logger.error(f"Google TTS conversion failed: {e}")
            return False
    
    async def text_to_speech(self, text: str, output_path: str, voice: str = None, rate: str = '+0%') -> bool:
        """Convert text to speech using Google TTS"""
        try:
            if not text or not text.strip():
                logger.error("TTS: Empty text provided")
                return False
            
            # Clean text for TTS
            text = text.strip()
            if len(text) > 500:  # Google TTS can handle longer texts
                text = text[:500] + "..."
                
            logger.info(f"TTS: Converting '{text[:50]}...' using Google TTS")
            
            # Run TTS in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                success = await loop.run_in_executor(
                    executor, 
                    self._text_to_speech_sync, 
                    text, 
                    output_path
                )
            
            return success
                
        except Exception as e:
            logger.error(f"TTS conversion failed: {e}")
            if os.path.exists(output_path):
                os.remove(output_path)
            return False
    
    async def generate_speech_for_subtitles(self, entries: List[Dict], voice_type: str = 'female') -> List[str]:
        """Generate speech audio files for each subtitle entry with precise timing"""
        logger.info(f"Generating speech for {len(entries)} subtitle entries using Google TTS")
        
        audio_files = []
        
        for i, entry in enumerate(entries):
            text = entry['text']
            if not text.strip():
                continue
                
            logger.info(f"Processing entry {i+1}/{len(entries)}: '{text[:50]}...'")
            
            # Generate audio file with MP3 extension (gTTS outputs MP3)
            audio_path = self.temp_dir / f"speech_{i:04d}.mp3"
            
            success = await self.text_to_speech(
                text=text,
                output_path=str(audio_path)
            )
            
            if success:
                audio_files.append(str(audio_path))
                logger.info(f"Successfully created audio file: {audio_path}")
            else:
                logger.error(f"Failed to generate speech for entry {i}: '{text[:100]}'")
                logger.error(f"Expected output path: {audio_path}")
        
        logger.info(f"Generated {len(audio_files)} speech files")
        return audio_files
    
    def _convert_wav_to_mp3(self, wav_path: str, mp3_path: str) -> bool:
        """Convert WAV file to MP3 using ffmpeg"""
        try:
            (
                ffmpeg
                .input(wav_path)
                .output(mp3_path, acodec='mp3', ab='128k')
                .run(overwrite_output=True, quiet=True)
            )
            return True
        except Exception as e:
            logger.error(f"WAV to MP3 conversion failed: {e}")
            return False
    
    async def adjust_audio_timing(self, audio_path: str, target_duration: float, output_path: str) -> bool:
        """Adjust audio duration to match target duration"""
        try:
            # Get current audio duration
            probe = ffmpeg.probe(audio_path)
            stream = probe['streams'][0] if probe['streams'] else {}
            current_duration = float(stream.get('duration', 0))
            if not current_duration and 'format' in probe:
                current_duration = float(probe['format'].get('duration', 0))
            
            if abs(current_duration - target_duration) < 0.05:  # Increased precision
                # Duration is close enough, just copy
                ffmpeg.input(audio_path).output(output_path, c='copy').run(overwrite_output=True, quiet=True)
                return True
            
            # Calculate speed factor
            speed_factor = current_duration / target_duration
            
            # FFmpeg atempo filter has limitations: must be between 0.5 and 2.0 for better quality
            # If the adjustment is too extreme, we'll use a different approach
            if speed_factor < 0.5 or speed_factor > 2.0:
                logger.warning(f"Speed factor {speed_factor:.2f} is outside optimal range (0.5-2.0)")
                
                if speed_factor > 2.0:
                    # Audio is much longer than target, truncate and speed up to max
                    (
                        ffmpeg
                        .input(audio_path, t=target_duration * 2.0)
                        .filter_('atempo', 2.0)
                        .output(output_path, acodec='mp3')
                        .run(overwrite_output=True, quiet=True)
                    )
                else:
                    # Audio is much shorter than target, add padding
                    (
                        ffmpeg
                        .input(audio_path)
                        .filter_('apad', pad_dur=target_duration)
                        .output(output_path, acodec='mp3', t=target_duration)
                        .run(overwrite_output=True, quiet=True)
                    )
            else:
                # Normal speed adjustment within optimal range
                (
                    ffmpeg
                    .input(audio_path)
                    .filter_('atempo', speed_factor)
                    .output(output_path, acodec='mp3')
                    .run(overwrite_output=True, quiet=True)
                )
            
            logger.info(f"Adjusted audio timing: {current_duration:.3f}s -> {target_duration:.3f}s (factor: {speed_factor:.3f})")
            return True
            
        except Exception as e:
            logger.error(f"Failed to adjust audio timing: {e}")
            # Fallback: just copy the file if adjustment fails
            try:
                ffmpeg.input(audio_path).output(output_path, c='copy').run(overwrite_output=True, quiet=True)
                logger.info(f"Used fallback copy for audio timing adjustment: {audio_path} -> {output_path}")
                return True
            except Exception as fallback_error:
                logger.error(f"Fallback copy also failed: {fallback_error}")
                return False
    
    async def create_dubbed_audio_channel(self, audio_files: List[str], entries: List[Dict], video_duration: float) -> str:
        """Create a complete dubbed audio channel with proper timing and silence gaps using a robust ffmpeg-python implementation."""
        if not audio_files or not entries:
            logger.error("No audio files or entries provided to create_dubbed_audio_channel")
            return ""
        
        output_path = str(self.temp_dir / "dubbed_audio_channel.mp3")
        
        try:
            # 1. Create a silent base track with the video's duration
            base_silent_track = ffmpeg.input(f'anullsrc=r=44100:cl=stereo', f='lavfi', t=video_duration)
            
            adjusted_audio_streams = []
            temp_adjusted_files = []

            # 2. Prepare each subtitle audio clip
            for i, (audio_file, entry) in enumerate(zip(audio_files, entries)):
                if not os.path.exists(audio_file):
                    logger.warning(f"Audio file does not exist, skipping: {audio_file}")
                    continue

                # Adjust audio clip duration to match subtitle duration
                target_duration = entry.get('duration')
                if not target_duration or target_duration <= 0:
                    logger.warning(f"Invalid target duration for entry {i}, skipping.")
                    continue

                adjusted_path = audio_file.replace('.mp3', '_adjusted.mp3')
                temp_adjusted_files.append(adjusted_path)

                if await self.adjust_audio_timing(audio_file, target_duration, adjusted_path):
                    if os.path.exists(adjusted_path):
                        start_time_ms = int(entry.get('start_time', 0) * 1000)
                        
                        # Create a delayed stream for each clip
                        adjusted_stream = ffmpeg.input(adjusted_path)
                        delayed_stream = adjusted_stream.filter('adelay', f'{start_time_ms}|{start_time_ms}')
                        adjusted_audio_streams.append(delayed_stream)
                    else:
                        logger.warning(f"Adjusted audio file was not created: {adjusted_path}")
                else:
                    logger.warning(f"Failed to adjust timing for {audio_file}")

            if not adjusted_audio_streams:
                logger.error("No valid audio streams to mix after timing adjustments.")
                # As a fallback, create a silent MP3 of the correct duration
                base_silent_track.output(output_path, acodec='mp3', ab='128k').run(overwrite_output=True, quiet=True)
                return output_path

            # 3. Mix all delayed audio streams with the base silent track
            all_inputs = [base_silent_track] + adjusted_audio_streams
            
            mixed_audio = ffmpeg.filter(
                all_inputs, 
                'amix', 
                inputs=len(all_inputs), 
                duration='first' # Duration should be that of the base silent track
            )
            
            # 4. Execute ffmpeg command
            mixed_audio.output(output_path, acodec='mp3', ab='128k').run(
                overwrite_output=True, 
                capture_stdout=True, 
                capture_stderr=True
            )

            logger.info(f"Successfully created dubbed audio channel: {output_path}")
            
            # 5. Cleanup temporary adjusted files
            for f_path in temp_adjusted_files:
                if os.path.exists(f_path):
                    os.remove(f_path)
            
            return output_path

        except ffmpeg.Error as e:
            logger.error("ffmpeg error during dubbed audio channel creation:")
            stderr_output = e.stderr.decode() if e.stderr else "No stderr output."
            logger.error(stderr_output)
            # Fallback to returning an empty path to indicate failure
            return ""
        except Exception as e:
            logger.error(f"An unexpected error occurred in create_dubbed_audio_channel: {e}")
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            return ""
    
    
    
    def cleanup_temp_files(self):
        """Clean up temporary TTS files"""
        try:
            for file in self.temp_dir.glob("*.mp3"):
                file.unlink()
            for file in self.temp_dir.glob("*.wav"):
                file.unlink()
            for file in self.temp_dir.glob("*.txt"):
                file.unlink()
            logger.info("Cleaned up temporary TTS files")
        except Exception as e:
            logger.error(f"Failed to cleanup TTS files: {e}")
    
    def get_available_voices(self) -> Dict[str, str]:
        """Get available TTS voices - simplified to single option"""
        return {
            'Varsayılan Ses': 'default'
        }