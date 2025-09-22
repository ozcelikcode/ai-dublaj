import subprocess
import os
import sys
import tempfile
import json
from pathlib import Path
from typing import Optional, Tuple
import logging
import asyncio
import re

logger = logging.getLogger(__name__)

class YouTubeServiceRobust:
    """
    Robust YouTube service using only subprocess calls to yt-dlp
    Completely avoids Python API encoding issues
    """
    def __init__(self):
        self.download_dir = Path("uploads")
        self.download_dir.mkdir(exist_ok=True)
    
    def _prepare_environment(self) -> dict:
        """Prepare environment for subprocess with proper encoding"""
        env = os.environ.copy()
        env.update({
            'PYTHONIOENCODING': 'utf-8',
            'PYTHONUTF8': '1',
            'PYTHONLEGACYWINDOWSSTDIO': '0',
            'LC_ALL': 'C.UTF-8' if sys.platform != 'win32' else 'en_US.UTF-8'
        })
        return env
    
    async def download_video(self, url: str) -> Tuple[str, Optional[str]]:
        """Download video using subprocess only"""
        try:
            logger.info(f"Downloading video from URL: {url}")
            
            # Clean URL
            if isinstance(url, bytes):
                url = url.decode('utf-8', errors='replace')
            url = str(url).strip()
            
            if not url:
                raise ValueError("URL cannot be empty")
            
            # Step 1: Get video ID first
            video_id = await self._get_video_id_safe(url)
            if not video_id:
                raise Exception("Could not extract video ID")
            
            # Step 2: Download video
            video_path = self.download_dir / f"{video_id}.mp4"
            subtitle_path = self.download_dir / f"{video_id}.en.srt"
            
            success = await self._download_video_safe(url, video_id)
            if not success:
                raise Exception("Video download failed")
            
            # Check results
            if video_path.exists():
                subtitle_exists = subtitle_path.exists()
                logger.info(f"Video downloaded: {video_id}, Subtitles: {subtitle_exists}")
                return str(video_path), str(subtitle_path) if subtitle_exists else None
            else:
                raise Exception("Downloaded video file not found")
                
        except Exception as e:
            logger.error(f"Video download error: {str(e)}")
            raise Exception(f"Video indirme hatası: {str(e)}")
    
    async def _get_video_id_safe(self, url: str) -> Optional[str]:
        """Safely extract video ID using subprocess"""
        try:
            # Use yt-dlp to get video ID only
            cmd = [
                sys.executable, '-m', 'yt_dlp',
                '--get-id',
                '--no-warnings',
                '--no-check-certificates',
                url
            ]
            
            logger.info(f"Getting video ID with command: {' '.join(cmd[:4])} [URL]")
            
            result = await self._run_subprocess_safe(cmd)
            
            if result['returncode'] == 0 and result['stdout']:
                video_id = result['stdout'].strip()
                if video_id and len(video_id) > 5:  # Basic validation
                    logger.info(f"Video ID extracted: {video_id}")
                    return video_id
                else:
                    logger.error(f"Invalid video ID: '{video_id}'")
            else:
                logger.error(f"Failed to get video ID: {result['stderr']}")
            
            return None
            
        except Exception as e:
            logger.error(f"Video ID extraction error: {e}")
            return None
    
    async def _download_video_safe(self, url: str, video_id: str) -> bool:
        """Safely download video using subprocess"""
        try:
            # Download command with minimal options
            cmd = [
                sys.executable, '-m', 'yt_dlp',
                '--format', 'best[ext=mp4]/best',
                '--output', str(self.download_dir / '%(id)s.%(ext)s'),
                '--write-auto-sub',
                '--sub-langs', 'en',
                '--sub-format', 'srt',
                '--no-warnings',
                '--no-check-certificates',
                '--restrict-filenames',  # Avoid special characters
                url
            ]
            
            logger.info(f"Downloading video with command: {' '.join(cmd[:8])} [URL]")
            
            result = await self._run_subprocess_safe(cmd, timeout=600)  # 10 minutes timeout
            
            if result['returncode'] == 0:
                logger.info(f"Video download completed for: {video_id}")
                return True
            else:
                logger.error(f"Download failed: {result['stderr']}")
                return False
                
        except Exception as e:
            logger.error(f"Video download error: {e}")
            return False
    
    async def _run_subprocess_safe(self, cmd: list, timeout: int = 120) -> dict:
        """Run subprocess with safe encoding handling using thread pool"""
        import concurrent.futures
        
        def _run_sync_subprocess():
            try:
                env = self._prepare_environment()
                
                logger.info(f"Executing subprocess: {' '.join(cmd[:4])} [...]")
                logger.info(f"Working directory: {Path.cwd()}")
                
                # Run subprocess synchronously
                result = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=env,
                    cwd=str(Path.cwd()),
                    timeout=timeout,
                    text=False  # Get bytes, not text
                )
                
                logger.info(f"Process completed with return code: {result.returncode}")
                
                # Decode output safely
                stdout = self._safe_decode(result.stdout)
                stderr = self._safe_decode(result.stderr)
                
                logger.info(f"STDOUT length: {len(stdout)}, STDERR length: {len(stderr)}")
                if stdout:
                    logger.info(f"STDOUT: {stdout[:200]}...")
                if stderr:
                    logger.warning(f"STDERR: {stderr[:200]}...")
                
                return {
                    'returncode': result.returncode,
                    'stdout': stdout,
                    'stderr': stderr
                }
                
            except subprocess.TimeoutExpired as e:
                logger.error(f"Process timeout after {timeout}s")
                return {
                    'returncode': -1,
                    'stdout': '',
                    'stderr': 'Process timeout'
                }
            except Exception as e:
                logger.error(f"Subprocess execution error: {e}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                return {
                    'returncode': -1,
                    'stdout': '',
                    'stderr': str(e)
                }
        
        # Run in thread pool to avoid blocking event loop
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as executor:
            return await loop.run_in_executor(executor, _run_sync_subprocess)
    
    def _safe_decode(self, data: bytes) -> str:
        """Safely decode bytes to string with fallback"""
        if not data:
            return ''
        
        encodings = ['utf-8', 'latin-1', 'cp1252', 'ascii']
        
        for encoding in encodings:
            try:
                return data.decode(encoding)
            except (UnicodeDecodeError, UnicodeError):
                continue
        
        # Last resort: decode with errors='replace'
        return data.decode('utf-8', errors='replace')
    
    async def get_video_info(self, url: str) -> dict:
        """Get video information safely"""
        try:
            if isinstance(url, bytes):
                url = url.decode('utf-8', errors='replace')
            url = str(url).strip()
            
            cmd = [
                sys.executable, '-m', 'yt_dlp',
                '--dump-json',
                '--no-warnings',
                '--no-check-certificates',
                url
            ]
            
            logger.info(f"Getting video info: {' '.join(cmd[:4])} [URL]")
            
            result = await self._run_subprocess_safe(cmd)
            
            if result['returncode'] == 0 and result['stdout']:
                try:
                    info = json.loads(result['stdout'])
                    return {
                        'title': info.get('title', ''),
                        'duration': info.get('duration', 0),
                        'thumbnail': info.get('thumbnail', ''),
                        'author': info.get('uploader', ''),
                        'view_count': info.get('view_count', 0)
                    }
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error: {e}")
                    raise Exception("Video bilgisi işlenemedi")
            else:
                logger.error(f"Failed to get video info: {result['stderr']}")
                raise Exception("Video bilgisi alınamadı")
                
        except Exception as e:
            logger.error(f"Video info error: {e}")
            raise Exception(f"Video bilgisi alınamadı: {str(e)}")
    
    def cleanup_files(self, video_id: str):
        """Clean up downloaded files"""
        try:
            patterns = [
                f"{video_id}.mp4",
                f"{video_id}.*.srt",  # Any language subtitle
                f"{video_id}.en.srt",
                f"{video_id}.webm",
                f"{video_id}.mkv"
            ]
            
            for pattern in patterns:
                if '*' in pattern:
                    # Use glob for pattern matching
                    import glob
                    files = glob.glob(str(self.download_dir / pattern))
                    for file_path in files:
                        try:
                            os.remove(file_path)
                            logger.info(f"Cleaned up: {file_path}")
                        except OSError:
                            pass
                else:
                    file_path = self.download_dir / pattern
                    if file_path.exists():
                        file_path.unlink()
                        logger.info(f"Cleaned up: {file_path}")
                        
        except Exception as e:
            logger.error(f"Cleanup error: {e}")
    
    def test_connection(self) -> bool:
        """Test if yt-dlp is working"""
        try:
            cmd = [sys.executable, '-m', 'yt_dlp', '--version']
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=10,
                env=self._prepare_environment()
            )
            
            if result.returncode == 0:
                logger.info(f"yt-dlp version: {result.stdout.strip()}")
                return True
            else:
                logger.error(f"yt-dlp test failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"yt-dlp test error: {e}")
            return False