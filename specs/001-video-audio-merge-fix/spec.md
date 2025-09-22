# Video and Audio Merging Fix

**Feature ID**: 001-video-audio-merge-fix  
**Priority**: Critical  
**Status**: Planning  
**Created**: 2025-09-10

## Problem Statement

The YouTube dublaj sistemi (YouTube dubbing system) is failing during the video and audio merging process. Users report that the system fails with "Video ve ses birleştirilemedi" (Video and audio could not be merged) error during the dubbing process.

Based on code analysis, the issue is in the `VideoService.replace_audio_track()` method which has multiple FFmpeg integration problems:

1. **FFmpeg Command Execution Failures**: Both subprocess and ffmpeg-python approaches failing
2. **Audio Track Mapping Issues**: Incorrect stream mapping causing merge failures  
3. **File Path Handling**: Windows path compatibility issues
4. **Error Handling**: Insufficient error detection and fallback mechanisms
5. **Audio Format Compatibility**: Potential codec mismatches between TTS output and video requirements

## Functional Requirements

### Core Requirements
1. **Reliable Video-Audio Merging**: System must successfully merge Turkish TTS audio with original video
2. **Cross-Platform Compatibility**: Must work on Windows, Linux, and macOS
3. **Multiple FFmpeg Approaches**: Support both direct subprocess and ffmpeg-python library
4. **Robust Error Handling**: Clear error messages and automatic fallback mechanisms
5. **Audio Format Flexibility**: Handle various TTS output formats (MP3, WAV, etc.)

### User Stories
1. **As a user**, I want to upload a YouTube video and receive a Turkish-dubbed version without merge failures
2. **As a developer**, I want clear error logs to debug FFmpeg issues when they occur
3. **As a system administrator**, I want the system to automatically retry with different approaches when initial merge fails

## Technical Requirements

### Current Architecture
- **Backend**: FastAPI (Python 3.8+)
- **Video Processing**: FFmpeg with python wrappers
- **Audio Processing**: Microsoft Edge TTS → MP3/WAV output
- **Video Service**: Handles video-audio synchronization and merging

### Performance Requirements
- Video processing must complete within 5 minutes for videos up to 10 minutes
- Memory usage should not exceed 2GB during processing
- System must handle videos up to 1GB in size

### Compatibility Requirements
- Support H.264/H.265 video codecs
- Support AAC/MP3 audio codecs  
- Windows file path compatibility (backslashes, long paths)
- FFmpeg versions 4.0+

## Success Criteria

1. **Primary**: 95% success rate for video-audio merging across different video formats
2. **Secondary**: Clear error reporting with specific failure reasons
3. **Tertiary**: Automatic fallback between different FFmpeg approaches
4. **Performance**: No regression in processing time
5. **Reliability**: System recovers gracefully from temporary failures

## Out of Scope

- Lip synchronization improvements (existing Wav2Lip integration)
- Video format conversion beyond current support
- Real-time video processing
- Video quality enhancement

## Dependencies

- FFmpeg binary installation
- ffmpeg-python library
- Python subprocess module
- Existing TTS service output
- File system write permissions

## Acceptance Tests

1. **Happy Path**: Upload YouTube video → Generate TTS → Merge successfully → Download dubbed video
2. **Error Recovery**: FFmpeg subprocess fails → Automatic retry with ffmpeg-python → Success
3. **File Format Support**: Test with MP4, AVI, MOV input videos
4. **Audio Format Support**: Test with MP3, WAV TTS output
5. **Large File Handling**: Process 1GB video file without memory issues
6. **Windows Path Handling**: Process files with spaces and special characters in paths

## Technical Constraints

- Must maintain backward compatibility with existing DubbingService
- Cannot modify TTS service output format requirements
- Must preserve existing video quality settings
- FFmpeg dependency must remain (no alternative video processing libraries)

## Risk Assessment

**High Risk**:
- FFmpeg installation variations across platforms
- File permission issues on different operating systems
- Memory constraints with large video files

**Medium Risk**:
- Audio codec compatibility between TTS and video
- Temporary file cleanup during failures
- Performance degradation with complex video formats

**Low Risk**:  
- API interface changes
- Configuration parameter adjustments