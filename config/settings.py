import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Debug mode
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# Server settings
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', 8000))

# Directory paths
UPLOADS_DIR = Path(os.getenv('UPLOADS_DIR', 'uploads'))
DOWNLOADS_DIR = Path(os.getenv('DOWNLOADS_DIR', 'downloads'))
STATIC_DIR = Path(os.getenv('STATIC_DIR', 'static'))
TEMPLATES_DIR = Path(os.getenv('TEMPLATES_DIR', 'templates'))

# Create directories if they don't exist
UPLOADS_DIR.mkdir(exist_ok=True)
DOWNLOADS_DIR.mkdir(exist_ok=True)
Path(UPLOADS_DIR / 'tts').mkdir(exist_ok=True)

# YouTube settings
YOUTUBE_MAX_DURATION = int(os.getenv('YOUTUBE_MAX_DURATION', 3600))  # 1 hour
YOUTUBE_MAX_FILE_SIZE = int(os.getenv('YOUTUBE_MAX_FILE_SIZE', 104857600))  # 100MB

# Translation settings
TRANSLATION_BATCH_SIZE = int(os.getenv('TRANSLATION_BATCH_SIZE', 5))
TRANSLATION_RATE_LIMIT = float(os.getenv('TRANSLATION_RATE_LIMIT', 0.1))
TRANSLATION_MAX_RETRIES = int(os.getenv('TRANSLATION_MAX_RETRIES', 3))

# TTS settings
TTS_VOICES = {
    'female': os.getenv('TTS_VOICE_FEMALE', 'tr-TR-FulyaNeural'),
    'male': os.getenv('TTS_VOICE_MALE', 'tr-TR-AhmetNeural'),
    'female_child': os.getenv('TTS_VOICE_FEMALE_CHILD', 'tr-TR-EmelNeural'),
    'male_child': os.getenv('TTS_VOICE_MALE_CHILD', 'tr-TR-TalipNeural')
}

# Video processing settings
VIDEO_QUALITY = {
    'high': os.getenv('VIDEO_QUALITY_HIGH', '2500k'),
    'medium': os.getenv('VIDEO_QUALITY_MEDIUM', '1500k'),
    'low': os.getenv('VIDEO_QUALITY_LOW', '800k')
}
AUDIO_BITRATE = os.getenv('AUDIO_BITRATE', '128k')

# Security settings
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', 30))

# Logging settings
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/dubbing.log')

# Create logs directory
Path(LOG_FILE).parent.mkdir(exist_ok=True)

# Supported file formats
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.avi', '.mov', '.mkv', '.wmv']
SUPPORTED_AUDIO_FORMATS = ['.mp3', '.wav', '.aac', '.ogg']
SUPPORTED_SUBTITLE_FORMATS = ['.srt', '.vtt']

# Rate limiting
RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', 100))  # requests per minute
RATE_LIMIT_WINDOW = int(os.getenv('RATE_LIMIT_WINDOW', 60))  # seconds

# CORS settings
CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')

# Database settings (for future use)
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./dubbing.db')

# Redis settings (for caching and task queue)
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')

# Celery settings (for async tasks)
CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379')
CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379')

# API keys (for future services)
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# Feature flags
ENABLE_CACHING = os.getenv('ENABLE_CACHING', 'True').lower() == 'true'
ENABLE_RATE_LIMITING = os.getenv('ENABLE_RATE_LIMITING', 'True').lower() == 'true'
ENABLE_METRICS = os.getenv('ENABLE_METRICS', 'False').lower() == 'true'

def get_settings() -> Dict[str, Any]:
    """Get all settings as a dictionary"""
    return {
        'debug': DEBUG,
        'host': HOST,
        'port': PORT,
        'uploads_dir': str(UPLOADS_DIR),
        'downloads_dir': str(DOWNLOADS_DIR),
        'static_dir': str(STATIC_DIR),
        'templates_dir': str(TEMPLATES_DIR),
        'youtube_max_duration': YOUTUBE_MAX_DURATION,
        'youtube_max_file_size': YOUTUBE_MAX_FILE_SIZE,
        'translation_batch_size': TRANSLATION_BATCH_SIZE,
        'translation_rate_limit': TRANSLATION_RATE_LIMIT,
        'translation_max_retries': TRANSLATION_MAX_RETRIES,
        'tts_voices': TTS_VOICES,
        'video_quality': VIDEO_QUALITY,
        'audio_bitrate': AUDIO_BITRATE,
        'secret_key': SECRET_KEY,
        'access_token_expire_minutes': ACCESS_TOKEN_EXPIRE_MINUTES,
        'log_level': LOG_LEVEL,
        'log_file': LOG_FILE,
        'supported_video_formats': SUPPORTED_VIDEO_FORMATS,
        'supported_audio_formats': SUPPORTED_AUDIO_FORMATS,
        'supported_subtitle_formats': SUPPORTED_SUBTITLE_FORMATS,
        'rate_limit_requests': RATE_LIMIT_REQUESTS,
        'rate_limit_window': RATE_LIMIT_WINDOW,
        'cors_origins': CORS_ORIGINS,
        'database_url': DATABASE_URL,
        'redis_url': REDIS_URL,
        'celery_broker_url': CELERY_BROKER_URL,
        'celery_result_backend': CELERY_RESULT_BACKEND,
        'google_api_key': GOOGLE_API_KEY,
        'openai_api_key': OPENAI_API_KEY,
        'enable_caching': ENABLE_CACHING,
        'enable_rate_limiting': ENABLE_RATE_LIMITING,
        'enable_metrics': ENABLE_METRICS,
    }