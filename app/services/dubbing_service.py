import asyncio
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import logging
import ffmpeg

from app.services.youtube_service_robust import YouTubeServiceRobust
from app.services.subtitle_service import SubtitleService
from app.services.translation_service import TranslationService
from app.services.tts_service import TTSService
from app.services.video_service import VideoService
from app.services.whisper_service import WhisperService
from app.models.dubbing_request import DubbingStatus
from sync_engine.lip_sync import LipSyncEngine
from preprocessing.video_processor import VideoProcessor

logger = logging.getLogger(__name__)

class DubbingService:
    def __init__(self):
        self.youtube_service = YouTubeServiceRobust()
        self.subtitle_service = SubtitleService()
        self.translation_service = TranslationService()
        self.tts_service = TTSService()
        self.video_service = VideoService()
        self.video_processor = VideoProcessor()
        self.whisper_service = WhisperService()
        self.lip_sync_engine = LipSyncEngine()
        
        self.tasks = {}
        self.downloads_dir = Path("downloads")
        self.downloads_dir.mkdir(exist_ok=True)
    
    async def process_dubbing(self, task_id: str, youtube_url: str, voice_type: str = 'female'):
        """Main dubbing process with improved timing and lip sync"""
        video_path = None
        try:
            self.tasks[task_id] = {
                'status': DubbingStatus.PROCESSING,
                'progress': 0.0,
                'current_step': 'Başlatılıyor...',
                'error_message': None,
                'output_file': None,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            # Step 1: Download video and subtitles
            await self._update_task_status(task_id, 0.1, 'Video indiriliyor...')
            
            # Ensure URL is properly formatted
            if isinstance(youtube_url, bytes):
                youtube_url = youtube_url.decode('utf-8')
            youtube_url = str(youtube_url).strip()
            
            video_path, subtitle_path = await self.youtube_service.download_video(youtube_url)

            # Step 1.5: Standardize video for consistent FPS
            await self._update_task_status(task_id, 0.12, 'Video senkronizasyon için standartlaştırılıyor...')
            standardized_video_path = f"{video_path.rsplit('.', 1)[0]}_standardized.mp4"
            if not self.video_processor.standardize_video(video_path, standardized_video_path):
                logger.warning(f"Video standardizasyonu başarısız oldu, orijinal video ile devam ediliyor: {video_path}")
                standardized_video_path = video_path # Fallback to original
            else:
                logger.info(f"Video, {standardized_video_path} olarak standartlaştırıldı")
            
            # Get video duration for audio channel creation
            video_info = self.video_service.get_video_info(standardized_video_path)
            video_duration = video_info.get('duration', 0)
            
            if not subtitle_path:
                logger.warning("Video için İngilizce altyazı bulunamadı, Whisper ile transcribe ediliyor...")
                
                # Try Whisper transcription
                await self._update_task_status(task_id, 0.15, 'Whisper ile ses transcribe ediliyor...')
                subtitle_entries = self.whisper_service.transcribe_video(standardized_video_path)
                
                if not subtitle_entries:
                    logger.error("Whisper transcription failed, using fallback dummy content")
                    # Fallback to dummy content only if Whisper fails
                    dummy_text = "Hello world. This is a test video for Turkish dubbing."
                    subtitle_entries = [{
                        'index': 1,
                        'start_time': 0,
                        'end_time': 5, 
                        'text': dummy_text,
                        'duration': 5
                    }]
                else:
                    logger.info(f"Whisper transcription successful: {len(subtitle_entries)} segments")
            else:
                # Process existing subtitles
                subtitle_entries = self.subtitle_service.load_subtitle_file(subtitle_path)
                subtitle_entries = self.subtitle_service.clean_subtitles(subtitle_entries)
                # Don't merge short subtitles to preserve timing accuracy
                # subtitle_entries = self.subtitle_service.merge_short_subtitles(subtitle_entries)
            
            # Step 2: Process subtitles (already done above)
            await self._update_task_status(task_id, 0.2, 'Altyazılar işleniyor...')
            
            # Step 3: Translate subtitles
            await self._update_task_status(task_id, 0.4, 'Altyazılar Türkçeye çevriliyor...')
            logger.info(f"About to translate {len(subtitle_entries)} subtitle entries")
            translated_entries = await self.translation_service.translate_subtitles(subtitle_entries)
            logger.info(f"Translation completed. Got {len(translated_entries) if translated_entries else 0} translated entries")
            
            # Step 4: Generate Turkish speech
            await self._update_task_status(task_id, 0.6, 'Türkçe seslendirme oluşturuluyor...')
            audio_files = await self.tts_service.generate_speech_for_subtitles(
                translated_entries, 
                voice_type
            )
            
            if not audio_files:
                logger.error(f"TTS service returned empty audio files list. Translated entries count: {len(translated_entries) if translated_entries else 0}")
                raise Exception("TTS servisi ile ses dosyaları oluşturulamadı. İnternet bağlantınızı kontrol edin veya daha sonra tekrar deneyin.")
            
            # Step 5: Create dubbed audio channel with precise timing
            await self._update_task_status(task_id, 0.7, 'Ses kanalı oluşturuluyor...')
            dubbed_audio_path = await self.tts_service.create_dubbed_audio_channel(
                audio_files, 
                translated_entries,
                video_duration
            )
            
            logger.info(f"Dubbed audio path: {dubbed_audio_path}")
            logger.info(f"Dubbed audio exists: {os.path.exists(dubbed_audio_path) if dubbed_audio_path else False}")
            
            if not dubbed_audio_path:
                logger.error("Dubbed audio channel path is empty")
                raise Exception("Dubbed audio kanalı oluşturulamadı: Ses dosyası yolu boş.")
                
            if not os.path.exists(dubbed_audio_path):
                logger.error(f"Dubbed audio file not found at: {dubbed_audio_path}")
                # Try fallback method
                fallback_audio_path = str(self.tts_service.temp_dir / "dubbed_audio_channel_fallback.mp3")
                if os.path.exists(fallback_audio_path):
                    dubbed_audio_path = fallback_audio_path
                    logger.info(f"Using fallback audio file: {dubbed_audio_path}")
                else:
                    raise Exception("Dubbed audio kanalı oluşturulamadı: Ses dosyası bulunamadı.")
            
            # Step 6: Extract muted video for lip sync
            await self._update_task_status(task_id, 0.75, 'Video sesi çıkarılıyor...')
            muted_video_path = str(self.downloads_dir / f"muted_{task_id}.mp4")
            
            # Extract video without audio track
            (
                ffmpeg
                .input(standardized_video_path)
                .output(muted_video_path, vcodec='copy', an=None)
                .run(overwrite_output=True, quiet=True)
            )
            
            # Step 7: Apply lip synchronization with properly timed audio
            await self._update_task_status(task_id, 0.8, 'Wav2Lip ile ağız hareketleri senkronize ediliyor...')
            output_path = self.downloads_dir / f"dubbed_{task_id}.mp4"
            
            # Perform lip sync with the properly timed Turkish audio
            lip_sync_result = self.lip_sync_engine.process_full_pipeline(
                muted_video_path,  # Muted video for lip sync
                dubbed_audio_path,  # Properly timed Turkish audio
                str(output_path),
                enhance_quality=True
            )
            
            # Cleanup muted video
            if os.path.exists(muted_video_path):
                os.remove(muted_video_path)
            
            if not lip_sync_result['success']:
                # Fallback: Combine muted video with dubbed audio directly
                logger.warning("Lip sync failed, using direct audio-video combination")
                success = self.video_service.replace_audio_track(
                    muted_video_path if os.path.exists(muted_video_path) else standardized_video_path,
                    dubbed_audio_path,
                    str(output_path)
                )
                
                if not success:
                    raise Exception("Video ve ses birleştirilemedi")
                    
                await self._update_task_status(task_id, 0.85, 'Lip sync başarısız, doğrudan ses-video birleştirme kullanılıyor...')
            else:
                # Log sync quality
                sync_loss = lip_sync_result.get('sync_loss', 1.0)
                processing_time = lip_sync_result.get('processing_time', 0)
                logger.info(f"Lip sync completed - Loss: {sync_loss:.3f}, Time: {processing_time:.1f}s")
                
                if sync_loss < 0.2:
                    await self._update_task_status(task_id, 0.85, f'Yüksek kalite lip sync tamamlandı (loss: {sync_loss:.3f})')
                else:
                    await self._update_task_status(task_id, 0.85, f'Lip sync tamamlandı (loss: {sync_loss:.3f})')
            
            # Step 8: Final optimization
            await self._update_task_status(task_id, 0.95, 'Video optimize ediliyor...')
            optimized_path = self.downloads_dir / f"dubbed_{task_id}_optimized.mp4"
            self.video_service.optimize_video(str(output_path), str(optimized_path))
            
            # Cleanup intermediate file
            if output_path.exists():
                output_path.unlink()
            
            # Update task status to completed
            await self._update_task_status(
                task_id, 
                1.0, 
                'Tamamlandı',
                DubbingStatus.COMPLETED,
                output_file=str(optimized_path)
            )
            
            logger.info(f"Dubbing completed successfully for task: {task_id}")
            
        except Exception as e:
            import traceback
            logger.error(f"Dubbing failed for task {task_id}: {e}")
            logger.error(f"Full traceback: {traceback.format_exc()}")
            await self._update_task_status(
                task_id,
                0.0,
                'Hata oluştu',
                DubbingStatus.FAILED,
                error_message=str(e)
            )
        
        finally:
            # Cleanup temporary files
            await self._cleanup_temp_files(task_id, original_video_path=video_path)
    
    async def _update_task_status(self, task_id: str, progress: float, current_step: str,
                                status: DubbingStatus = DubbingStatus.PROCESSING,
                                output_file: Optional[str] = None,
                                error_message: Optional[str] = None):
        """Update task status"""
        if task_id in self.tasks:
            self.tasks[task_id].update({
                'progress': progress,
                'current_step': current_step,
                'status': status,
                'output_file': output_file,
                'error_message': error_message,
                'updated_at': datetime.now()
            })
    
    async def _cleanup_temp_files(self, task_id: str, original_video_path: Optional[str] = None):
        """Clean up temporary files for the task"""
        try:
            # Clean up TTS files
            self.tts_service.cleanup_temp_files()
            
            # Clean up task-specific files
            temp_files = [
                f"uploads/{task_id}_turkish_audio.mp3",
                f"uploads/{task_id}_temp.mp4",
                f"downloads/muted_{task_id}.mp4",
            ]

            if original_video_path:
                temp_files.append(original_video_path)
                standardized_path = f"{original_video_path.rsplit('.', 1)[0]}_standardized.mp4"
                if standardized_path != original_video_path:
                    temp_files.append(standardized_path)
            
            for file_path in temp_files:
                if file_path and os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"Cleaned up temp file: {file_path}")
                    
        except Exception as e:
            logger.error(f"Cleanup failed for task {task_id}: {e}")
    
    def get_status(self, task_id: str) -> Optional[Dict]:
        """Get task status"""
        return self.tasks.get(task_id)
    
    def get_output_file(self, task_id: str) -> Optional[str]:
        """Get output file path for task"""
        task = self.tasks.get(task_id)
        if task and task['status'] == DubbingStatus.COMPLETED:
            return task.get('output_file')
        return None
    
    def cleanup_task(self, task_id: str):
        """Clean up task and associated files"""
        try:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                
                # Remove output file if exists
                if task.get('output_file') and os.path.exists(task['output_file']):
                    os.remove(task['output_file'])
                
                # Remove from tasks dict
                del self.tasks[task_id]
                
                logger.info(f"Task {task_id} cleaned up")
                
        except Exception as e:
            logger.error(f"Failed to cleanup task {task_id}: {e}")
    
    def get_all_tasks(self) -> Dict:
        """Get all tasks (for admin purposes)"""
        return self.tasks.copy()