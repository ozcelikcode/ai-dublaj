# Quickstart Guide: Perfect Wav2Lip Integration Testing

**Version**: 1.2.0  
**Date**: 2025-09-10  
**Context**: Professional-grade lip synchronization testing scenarios

## Overview

This quickstart guide provides step-by-step testing scenarios to validate the enhanced Wav2Lip integration that addresses the user requirement: **"Videoya gerçek sesler aktarılmış fakat Wav2Lip tam olarak çalışmıyor. Bu uygulama tam zamanlı ve sorunsuz çalışması gerek. Önceki ses ile dublaj arasında mükemmel bir uyum olmalı."**

## Prerequisites

### System Requirements
- **OS**: Windows 10+ or Linux Ubuntu 18.04+
- **Python**: 3.11+
- **Memory**: 4GB RAM minimum (8GB recommended)
- **Storage**: 5GB free space (for models and temporary files)
- **GPU**: NVIDIA GPU with 2GB+ VRAM (optional but recommended)

### Dependencies
```bash
# Install core dependencies
pip install -r requirements.txt

# Install additional dependencies for enhanced features
pip install mediapipe torch torchvision torchaudio
pip install opencv-python-headless ffmpeg-python
pip install whisper openai transformers

# For GPU acceleration (NVIDIA only)
pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu121
```

### Test Data Setup
```bash
# Create test directories
mkdir -p uploads downloads models test_data

# Download test video (replace with actual test video)
# Place a 30-60 second test video in uploads/test_video.mp4
```

## Quick Start Scenarios

### Scenario 1: Basic Professional Lip Sync Test

**Purpose**: Validate that enhanced Wav2Lip produces professional-quality results.

**Expected Result**: sync_loss ≤ 0.15, confidence_score ≥ 0.8

```bash
# 1. Start the application
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 2. Test professional lip sync processing (in new terminal)
curl -X POST "http://localhost:8000/api/lip-sync/process" \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/uploads/test_video.mp4",
    "audio_path": "/uploads/test_turkish_audio.mp3", 
    "output_path": "/downloads/professional_sync_test.mp4",
    "quality_level": "professional",
    "enhance_quality": true,
    "gpu_acceleration": true
  }'

# Expected response:
# {
#   "task_id": "lip-sync-xxxxx",
#   "status": "queued", 
#   "message": "Lip sync işlemi başlatıldı"
# }

# 3. Monitor processing status
curl "http://localhost:8000/api/lip-sync/status/lip-sync-xxxxx"

# Expected final response:
# {
#   "task_id": "lip-sync-xxxxx",
#   "status": "completed",
#   "progress": 1.0,
#   "sync_metrics": {
#     "sync_loss": 0.12,
#     "confidence_score": 0.87,
#     "quality_grade": "professional",
#     "quality_description": "Mükemmel senkronizasyon kalitesi"
#   }
# }
```

**Success Criteria**:
- ✅ Response contains task_id
- ✅ Processing completes without errors
- ✅ sync_loss ≤ 0.15 (professional threshold)
- ✅ confidence_score ≥ 0.8
- ✅ quality_grade = "professional"
- ✅ Turkish quality description provided
- ✅ Output video file created

### Scenario 2: Complete Dubbing Pipeline Test

**Purpose**: Test full YouTube → Wav2Lip pipeline with "mükemmel uyum" (perfect harmony).

**Expected Result**: Complete dubbing with professional lip synchronization.

```bash
# 1. Start complete dubbing process
curl -X POST "http://localhost:8000/api/dubbing/process" \
  -H "Content-Type: application/json" \
  -d '{
    "youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "voice_type": "female",
    "quality_level": "professional", 
    "enable_lip_sync": true,
    "enhance_quality": true
  }'

# Expected response:
# {
#   "task_id": "dubbing-xxxxx",
#   "status": "processing",
#   "message": "Dublaj işlemi başlatıldı", 
#   "estimated_duration": 180,
#   "pipeline_stages": [
#     "Video indirme",
#     "Whisper transkripsiyonu",
#     "Türkçe çeviri", 
#     "TTS ses üretimi",
#     "Wav2Lip senkronizasyonu",
#     "Kalite iyileştirme"
#   ]
# }

# 2. Monitor pipeline progression
watch -n 5 'curl -s "http://localhost:8000/api/dubbing/status/dubbing-xxxxx" | jq'

# 3. Download final video
curl -o "final_dubbed_video.mp4" \
  "http://localhost:8000/api/dubbing/download/dubbing-xxxxx"
```

**Success Criteria**:
- ✅ All pipeline stages execute successfully
- ✅ Wav2Lip processing achieves professional quality
- ✅ meets_professional_standards = true

### Scenario 3: Face Detection Analysis Test

**Purpose**: Validate advanced face detection capabilities for optimal lip sync.

**Expected Result**: High detection rate with suitability assessment.

```bash
# 1. Analyze video for face detection suitability
curl -X POST "http://localhost:8000/api/face-detection/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/uploads/test_video.mp4",
    "detection_method": "mediapipe",
    "sample_frames": 30
  }'

# Expected response:
# {
#   "total_frames": 900,
#   "analyzed_frames": 30, 
#   "faces_detected": 28,
#   "suitable_for_processing": true,
#   "average_confidence": 0.92,
#   "detection_rate": 0.93,
#   "quality_assessment": "excellent",
#   "recommendations": [
#     "Video kalitesi lip sync için uygun",
#     "MediaPipe algılama önerilir"
#   ]
# }
```

**Success Criteria**:
- ✅ detection_rate ≥ 0.8 (80% of frames)
- ✅ average_confidence ≥ 0.7
- ✅ suitable_for_processing = true
- ✅ Turkish recommendations provided

## Integration Testing

### Contract Test Execution

```bash
# Run contract tests to validate API compliance
cd tests/contract

# Test Wav2Lip service contracts
python -m pytest test_wav2lip_service_contract.py -v

# Expected: All tests should pass after implementation

# Test dubbing service contracts  
python -m pytest test_dubbing_service_contract.py -v

# Expected: All tests should pass after implementation
```

### Performance Validation

```bash
# Monitor processing times for different video lengths
time curl -X POST "http://localhost:8000/api/lip-sync/process" \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "/uploads/60_second_video.mp4",
    "audio_path": "/uploads/60_second_audio.mp3",
    "output_path": "/downloads/perf_test.mp4"
  }'

# Expected: Processing completes in ≤ 30 seconds for 1 minute of video
```

**Performance Success Criteria**:
- ✅ Processing time ≤ 30 seconds per minute of video
- ✅ Memory usage ≤ 2GB during processing
- ✅ GPU processing ≥ 15 FPS (when available)
- ✅ CPU fallback ≥ 1 FPS

## Quality Assurance Checklist

### User Requirement Validation

- [ ] **Real Audio Integration**: "Videoya gerçek sesler aktarılmış"
  - Real Wav2Lip models loaded (not dummy models)
  - Professional-grade lip synchronization achieved
  - Audio-visual sync quality metrics validated

- [ ] **Wav2Lip Functionality**: "Wav2Lip tam olarak çalışmıyor" → FIXED
  - Enhanced face detection (MediaPipe primary)
  - Real trained model integration (wav2lip_gan.pth)
  - Quality enhancement pipeline (Real-ESRGAN)

- [ ] **Seamless Operation**: "Tam zamanlı ve sorunsuz çalışması gerek"
  - Robust error handling and fallback strategies
  - GPU acceleration with graceful CPU fallback
  - Performance targets met (<30s per minute of video)

- [ ] **Perfect Harmony**: "Mükemmel bir uyum olmalı"
  - Professional quality threshold (sync_loss ≤ 0.15)
  - High confidence scores (≥ 0.8)
  - Quality validation and metrics reporting

### Technical Validation

- [ ] **API Contract Compliance**: All endpoints follow OpenAPI specifications
- [ ] **Error Handling**: Turkish error messages and helpful suggestions
- [ ] **Performance**: Memory usage ≤ 2GB, processing speed targets met
- [ ] **Quality Metrics**: Comprehensive sync quality reporting
- [ ] **Fallback Strategies**: GPU→CPU, MediaPipe→OpenCV→MTCNN
- [ ] **User Experience**: All status messages in Turkish

## Troubleshooting

### Common Issues and Solutions

**Issue**: "Video dosyası bulunamadı"
- **Solution**: Verify file path exists and is readable
- **Command**: `ls -la /uploads/test_video.mp4`

**Issue**: Low sync quality (sync_loss > 0.2)
- **Solution**: Enable GPU acceleration and quality enhancement
- **Settings**: `gpu_acceleration: true, enhance_quality: true`

**Issue**: "GPU acceleration not available"
- **Solution**: Verify CUDA installation or use CPU fallback
- **Command**: `python -c "import torch; print(torch.cuda.is_available())"`

**Issue**: Processing timeout
- **Solution**: Check video length and reduce quality level if needed
- **Alternative**: Use quality_level: "acceptable" for faster processing

### Debug Commands

```bash
# Check GPU status
nvidia-smi

# Verify models are loaded
ls -la models/

# Monitor processing logs
tail -f logs/debug.log

# Check API health
curl "http://localhost:8000/health"
```

## Success Metrics

### Quantitative Metrics
- **Sync Quality**: sync_loss ≤ 0.15 for professional grade
- **Confidence**: confidence_score ≥ 0.8 for reliability
- **Performance**: ≤ 30 seconds processing per minute of video
- **Memory**: ≤ 2GB RAM usage during processing
- **Reliability**: >95% success rate for valid inputs

### Qualitative Metrics  
- **User Experience**: All messages in Turkish
- **Error Handling**: Informative and actionable error messages
- **Visual Quality**: Perceptually seamless lip synchronization
- **Audio Quality**: Clear Turkish dubbing with proper timing
- **System Stability**: Graceful handling of edge cases

---

**Note**: This quickstart guide validates the implementation addresses the core user requirement: **"mükemmel bir uyum olmalı"** (perfect harmony must exist) through comprehensive testing scenarios and quality validation.