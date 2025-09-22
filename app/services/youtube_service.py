import yt_dlp
import os
import subprocess
import sys
import tempfile
import json
from pathlib import Path
from typing import Optional, Tuple
import logging
import asyncio

logger = logging.getLogger(__name__)

class YouTubeService:
    def __init__(self):
        self.download_dir = Path("uploads")
        self.download_dir.mkdir(exist_ok=True)
        
        self.ydl_opts = {
            'format': 'best[ext=mp4]',
            'outtmpl': str(self.download_dir / '%(id)s.%(ext)s'),
            'writeautomaticsub': True,
            'subtitleslangs': ['en'],
            'subtitlesformat': 'srt',
            'quiet': True,
            'no_warnings': True,
        }
    
    async def download_video(self, url: str) -> Tuple[str, Optional[str]]:
        """Download video using yt-dlp with encoding fixes"""
        try:
            logger.info(f"Downloading video from URL: {url}")
            
            # Ensure URL is properly encoded and clean
            if isinstance(url, bytes):
                url = url.decode('utf-8')
            
            # Clean and validate URL
            url = str(url).strip()
            if not url:
                raise ValueError("URL cannot be empty")
            
            # Set encoding environment variables before import
            os.environ['PYTHONIOENCODING'] = 'utf-8'
            os.environ['PYTHONUTF8'] = '1'
            
            # Force reload locale settings
            import locale
            try:
                locale.setlocale(locale.LC_ALL, 'C.UTF-8')
            except:
                try:
                    locale.setlocale(locale.LC_ALL, '')
                except:
                    pass
            
            # Create a custom hook to handle progress without encoding issues
            def progress_hook(d):
                # Simply ignore progress to avoid encoding issues
                pass
            
            # Update ydl_opts with encoding fixes
            ydl_opts = {
                'format': 'best[ext=mp4]',
                'outtmpl': str(self.download_dir / '%(id)s.%(ext)s'),
                'writeautomaticsub': True,
                'subtitleslangs': ['en'],
                'subtitlesformat': 'srt',
                'quiet': True,
                'no_warnings': True,
                'encoding': 'utf-8',
                'progress_hooks': [progress_hook],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_id = info['id']
                video_path = self.download_dir / f"{video_id}.mp4"
                subtitle_path = self.download_dir / f"{video_id}.en.srt"
                
                if subtitle_path.exists():
                    logger.info(f"Video and subtitles downloaded successfully: {video_id}")
                    return str(video_path), str(subtitle_path)
                else:
                    logger.info(f"Video downloaded without subtitles: {video_id}")
                    return str(video_path), None
                    
        except Exception as e:
            logger.error(f"Error downloading video: {str(e)}")
            raise Exception(f"Video indirme hatası: {str(e)}")
    
    async def _get_video_id_subprocess_UNUSED(self, url: str) -> Optional[str]:
        """Get video ID using subprocess"""
        try:
            # Create command to get video info
            cmd = [
                sys.executable, "-m", "yt_dlp",
                "--get-id",
                "--no-warnings",
                url
            ]
            
            logger.info(f"Running command: {' '.join(cmd)}")
            
            # Set environment for proper encoding
            env = os.environ.copy()
            env.update({
                'PYTHONIOENCODING': 'utf-8',
                'PYTHONUTF8': '1'
            })
            
            # Run subprocess
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
                cwd=str(self.download_dir.parent)
            )
            
            stdout, stderr = await result.communicate()
            
            logger.info(f"Return code: {result.returncode}")
            logger.info(f"Stdout: {stdout.decode('utf-8', errors='replace')}")
            logger.info(f"Stderr: {stderr.decode('utf-8', errors='replace')}")
            
            if result.returncode == 0 and stdout:
                video_id = stdout.decode('utf-8').strip()
                logger.info(f"Extracted video ID: {video_id}")
                return video_id
            else:
                logger.error(f"Failed to get video ID. Return code: {result.returncode}")
                logger.error(f"Stderr: {stderr.decode('utf-8', errors='replace')}")
                return None
                
        except Exception as e:
            logger.error(f"Subprocess video ID extraction failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    async def _download_with_subprocess_UNUSED(self, url: str, video_id: str) -> bool:
        """Download video using subprocess"""
        try:
            # Create download command
            cmd = [
                sys.executable, "-m", "yt_dlp",
                "--format", "best[ext=mp4]",
                "--output", str(self.download_dir / "%(id)s.%(ext)s"),
                "--write-auto-sub",
                "--sub-lang", "en",
                "--sub-format", "srt",
                "--no-warnings",
                url
            ]
            
            # Set environment for proper encoding
            env = os.environ.copy()
            env.update({
                'PYTHONIOENCODING': 'utf-8',
                'PYTHONUTF8': '1'
            })
            
            # Run subprocess
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env
            )
            
            stdout, stderr = await result.communicate()
            
            if result.returncode == 0:
                logger.info(f"Video downloaded successfully via subprocess: {video_id}")
                return True
            else:
                logger.error(f"Subprocess download failed: {stderr.decode('utf-8')}")
                return False
                
        except Exception as e:
            logger.error(f"Subprocess download failed: {e}")
            return False
    
    async def get_video_info(self, url: str) -> dict:
        """Get video info using subprocess"""
        try:
            # Ensure URL is properly encoded and clean
            if isinstance(url, bytes):
                url = url.decode('utf-8')
            url = str(url).strip()
            
            # Create command to get video info as JSON
            cmd = [
                sys.executable, "-m", "yt_dlp",
                "--dump-json",
                "--no-warnings",
                url
            ]
            
            # Set environment for proper encoding
            env = os.environ.copy()
            env.update({
                'PYTHONIOENCODING': 'utf-8',
                'PYTHONUTF8': '1'
            })
            
            # Run subprocess
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env
            )
            
            stdout, stderr = await result.communicate()
            
            if result.returncode == 0:
                info = json.loads(stdout.decode('utf-8'))
                return {
                    'title': info.get('title', ''),
                    'duration': info.get('duration', 0),
                    'thumbnail': info.get('thumbnail', ''),
                    'author': info.get('uploader', ''),
                    'view_count': info.get('view_count', 0)
                }
            else:
                logger.error(f"Failed to get video info: {stderr.decode('utf-8')}")
                raise Exception("Video bilgisi alınamadı")
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            raise Exception(f"Video bilgisi işlenemedi: {str(e)}")
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            raise Exception(f"Video bilgisi alınamadı: {str(e)}")
    
    def cleanup_files(self, video_id: str):
        try:
            video_path = self.download_dir / f"{video_id}.mp4"
            subtitle_path = self.download_dir / f"{video_id}.en.srt"
            
            if video_path.exists():
                video_path.unlink()
            if subtitle_path.exists():
                subtitle_path.unlink()
                
            logger.info(f"Cleaned up files for video: {video_id}")
        except Exception as e:
            logger.error(f"Error cleaning up files: {str(e)}")