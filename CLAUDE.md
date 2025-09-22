# YouTube Dublaj Sistemi - Claude Code Context

Auto-generated context for Claude Code development. Last updated: 2025-09-10

## Active Technologies

### Core Stack
- **Python 3.8+** - Main language
- **FastAPI** - Web framework
- **FFmpeg + ffmpeg-python** - Video/audio processing
- **yt-dlp** - YouTube video downloading  
- **edge-tts** - Text-to-speech
- **pytest** - Testing framework

### Video Processing (Current Focus - 001-video-audio-merge-fix)
- FFmpeg binary required in system PATH
- Multiple strategy approach: subprocess → ffmpeg-python fallback
- Cross-platform file path handling (Windows/Linux/macOS)
- AAC audio codec for output, supports MP3/WAV input

## Project Structure
```
app/
├── services/
│   ├── video_service.py          # Video-audio merging (CURRENT FIX TARGET)
│   ├── dubbing_service.py        # Main orchestration
│   ├── youtube_service.py        # Video downloading
│   ├── tts_service.py           # Text-to-speech
│   └── translation_service.py   # Google Translate
├── api/routes.py                # FastAPI endpoints
└── models/dubbing_request.py    # Data models

specs/001-video-audio-merge-fix/  # Current feature documentation
├── spec.md                      # Feature requirements
├── plan.md                      # Implementation plan
├── research.md                  # Technical research
├── data-model.md               # Data structures
├── quickstart.md               # Testing guide
└── contracts/                  # Test contracts
```

## Current Issue (001-video-audio-merge-fix)

**Problem**: VideoService.replace_audio_track() fails with "Video ve ses birleştirilemedi" error

**Root Cause**: FFmpeg integration issues
- Subprocess command execution failures
- Windows path handling problems
- Insufficient error handling and fallback

**Solution Approach**:
1. Multi-strategy FFmpeg execution (subprocess + ffmpeg-python)
2. Enhanced error logging with FFmpeg output capture
3. Cross-platform file path normalization
4. Comprehensive test coverage with TDD approach

## Development Patterns

### Testing (NON-NEGOTIABLE)
- **RED-GREEN-Refactor** cycle strictly enforced
- Contract tests in `specs/*/contracts/` must fail initially
- Real dependencies (actual FFmpeg, real video files) 
- Test order: Contract → Integration → E2E → Unit

### Error Handling
```python
# Pattern for service methods
try:
    result = self._execute_with_strategies(args)
    logger.info(f"Operation successful: {result}")
    return result
except Exception as e:
    logger.error(f"Operation failed: {e}", extra={"context": "details"})
    return self._create_error_result(str(e))
```

### File Path Handling
```python
import os
# Always normalize paths for cross-platform compatibility
normalized_path = os.path.normpath(input_path)
quoted_path = f'"{normalized_path}"' if ' ' in normalized_path else normalized_path
```

## Commands

### Development
```bash
# Start development server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run tests (TDD workflow)
python -m pytest specs/001-video-audio-merge-fix/contracts/ -v

# Test video processing directly
python -c "from app.services.video_service import VideoService; s = VideoService(); print(s.replace_audio_track('video.mp4', 'audio.mp3', 'output.mp4'))"
```

### Debugging
```bash
# Check FFmpeg installation
ffmpeg -version

# Monitor application logs
tail -f logs/dubbing.log

# Test API endpoint
curl -X POST "http://localhost:8000/api/dub" -H "Content-Type: application/json" -d '{"youtube_url": "URL", "voice_type": "female"}'
```

## Code Style

### Python Conventions
- Follow PEP 8
- Type hints for public methods
- Docstrings for classes and complex methods
- Use existing logging patterns: `logger = logging.getLogger(__name__)`

### Service Layer Pattern
```python
class VideoService:
    def __init__(self):
        self.uploads_dir = Path("uploads")
        # Initialize resources
    
    def public_method(self, args) -> ReturnType:
        """Public API method with clear return type"""
        return self._private_implementation(args)
    
    def _private_implementation(self, args):
        """Private method with detailed implementation"""
        # Implementation details
```

### FFmpeg Integration
```python
# Preferred pattern for FFmpeg calls
def _execute_ffmpeg_subprocess(self, cmd_args):
    try:
        result = subprocess.run(
            cmd_args, 
            capture_output=True, 
            text=True, 
            timeout=300
        )
        if result.returncode != 0:
            logger.error(f"FFmpeg failed: {result.stderr}")
            return False
        return True
    except subprocess.TimeoutExpired:
        logger.error("FFmpeg timeout after 5 minutes")
        return False
```

## Recent Changes
- **001-video-audio-merge-fix**: Enhanced VideoService error handling and multi-strategy FFmpeg execution
- Added comprehensive test contracts for video-audio merging
- Improved cross-platform file path compatibility

## Performance Guidelines
- **Video Processing**: <5min for 10min videos, <2GB memory usage
- **File Size Limits**: 1GB max video size
- **Timeouts**: 300s for FFmpeg operations
- **Memory Management**: Explicit cleanup of temporary files

## Dependencies
```python
# Core dependencies (requirements.txt)
fastapi>=0.68.0
uvicorn>=0.15.0
ffmpeg-python>=0.2.0
yt-dlp>=2023.1.6
edge-tts>=6.1.0
googletrans>=4.0.0
pytest>=7.0.0  # Development
```

<!-- MANUAL ADDITIONS START -->
<!-- Add manual context here that should be preserved across updates -->
<!-- MANUAL ADDITIONS END -->