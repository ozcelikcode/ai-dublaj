# Data Model: Perfect Wav2Lip Integration

**Version**: 1.2.0  
**Date**: 2025-09-10  
**Context**: Professional-grade lip synchronization entities for seamless dubbing

## Core Entities

### 1. SyncQualityMetrics
Professional lip synchronization quality measurement and validation.

```python
@dataclass
class SyncQualityMetrics:
    """Professional lip sync quality metrics for validation"""
    sync_loss: float                # Target: <0.2 for professional quality
    confidence_score: float         # Target: >0.8 for reliability  
    temporal_consistency: float     # Frame-to-frame stability (0.0-1.0)
    quality_grade: str             # 'professional', 'good', 'acceptable', 'poor'
    processing_time: float         # Seconds taken for processing
    face_detection_confidence: float # Face detection accuracy (0.0-1.0)
    
    # Quality thresholds (class constants)
    PROFESSIONAL_THRESHOLD = 0.15   # Excellent sync
    GOOD_THRESHOLD = 0.2           # Current threshold maintained
    ACCEPTABLE_THRESHOLD = 0.3     # Minimum acceptable
    
    def is_professional_quality(self) -> bool:
        return self.sync_loss <= self.PROFESSIONAL_THRESHOLD and self.confidence_score >= 0.8
    
    def get_quality_description(self) -> str:
        if self.sync_loss <= self.PROFESSIONAL_THRESHOLD:
            return "Mükemmel senkronizasyon kalitesi"
        elif self.sync_loss <= self.GOOD_THRESHOLD:
            return "İyi senkronizasyon kalitesi"
        elif self.sync_loss <= self.ACCEPTABLE_THRESHOLD:
            return "Kabul edilebilir senkronizasyon kalitesi"
        else:
            return "Düşük senkronizasyon kalitesi"
```

**Validation Rules**:
- sync_loss: 0.0 ≤ value ≤ 1.0 (lower is better)
- confidence_score: 0.0 ≤ value ≤ 1.0 (higher is better)
- temporal_consistency: 0.0 ≤ value ≤ 1.0 (higher is better)
- quality_grade: Must be one of ['professional', 'good', 'acceptable', 'poor']
- processing_time: Must be > 0
- face_detection_confidence: 0.0 ≤ value ≤ 1.0

### 2. VideoProcessingState
State management for video processing pipeline with professional tracking.

```python
@dataclass 
class VideoProcessingState:
    """Comprehensive video processing state tracking"""
    task_id: str                    # Unique processing identifier
    status: ProcessingStatus        # Current processing stage
    progress: float                 # 0.0 to 1.0 completion percentage
    current_step: str              # Human-readable current operation
    
    # Input/Output paths
    original_video_path: str        # Source video file
    audio_path: str                # Turkish TTS audio file  
    output_path: str               # Final processed video
    
    # Processing metadata
    video_duration: float          # Total video duration in seconds
    total_frames: int              # Number of frames to process
    processed_frames: int          # Frames completed so far
    
    # Quality tracking
    sync_metrics: Optional[SyncQualityMetrics] = None
    face_detection_results: List['FaceDetectionResult'] = field(default_factory=list)
    
    # Timing information
    started_at: datetime           # Processing start time
    updated_at: datetime          # Last status update
    estimated_completion: Optional[datetime] = None  # ETA calculation
    
    # Error handling
    error_message: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3

    def get_eta_minutes(self) -> Optional[float]:
        """Calculate estimated time remaining in minutes"""
        if self.progress <= 0:
            return None
        elapsed = (self.updated_at - self.started_at).total_seconds()
        total_estimated = elapsed / self.progress
        remaining = total_estimated - elapsed
        return max(0, remaining / 60)
    
    def can_retry(self) -> bool:
        """Check if processing can be retried on failure"""
        return self.retry_count < self.max_retries
```

**State Transitions**:
- QUEUED → DOWNLOADING → TRANSCRIBING → TRANSLATING → GENERATING_TTS → LIP_SYNCING → OPTIMIZING → COMPLETED
- Any state → FAILED (with error_message)
- FAILED → QUEUED (if can_retry() is True)

### 3. FaceDetectionResult
Advanced face detection data for professional lip sync processing.

```python
@dataclass
class FaceDetectionResult:
    """Face detection result with professional tracking"""
    frame_number: int              # Frame index in video
    timestamp: float               # Time position in seconds
    
    # Face bounding box (normalized 0.0-1.0)
    x: float                       # Left edge
    y: float                       # Top edge  
    width: float                   # Box width
    height: float                  # Box height
    
    # Detection quality metrics
    confidence: float              # Detection confidence (0.0-1.0)
    face_size: int                # Face area in pixels
    detection_method: str         # 'mediapipe', 'opencv', 'mtcnn'
    
    # Face analysis for lip sync
    mouth_region: Optional[Tuple[int, int, int, int]] = None  # Mouth bounding box
    face_angle: Optional[float] = None                        # Head rotation angle
    lighting_quality: Optional[float] = None                  # Lighting assessment
    blur_score: Optional[float] = None                       # Image sharpness

    def is_suitable_for_lip_sync(self) -> bool:
        """Check if face detection is good enough for lip synchronization"""
        if self.confidence < 0.7:
            return False
        if self.face_size < 64:  # Minimum face size for processing
            return False
        if self.face_angle and abs(self.face_angle) > 45:  # Too much head rotation
            return False
        if self.blur_score and self.blur_score < 0.3:  # Too blurry
            return False
        return True
    
    def get_quality_description(self) -> str:
        if self.confidence >= 0.9:
            return "Mükemmel yüz tespiti"
        elif self.confidence >= 0.8:
            return "İyi yüz tespiti"
        elif self.confidence >= 0.7:
            return "Kabul edilebilir yüz tespiti"
        else:
            return "Düşük kalite yüz tespiti"
```

**Validation Rules**:
- All coordinates: 0.0 ≤ value ≤ 1.0 (normalized)
- confidence: 0.0 ≤ value ≤ 1.0
- face_size: Must be > 0
- detection_method: Must be one of ['mediapipe', 'opencv', 'mtcnn']
- face_angle: -180.0 ≤ value ≤ 180.0 (if provided)

### 4. ProcessingStatus (Enum)
Comprehensive processing status enumeration.

```python
class ProcessingStatus(str, Enum):
    """Processing pipeline status stages"""
    QUEUED = "queued"                      # Task queued for processing
    DOWNLOADING = "downloading"            # Downloading video from source
    EXTRACTING_AUDIO = "extracting_audio"  # Extracting audio track
    TRANSCRIBING = "transcribing"          # Whisper transcription
    TRANSLATING = "translating"            # Translation to Turkish
    GENERATING_TTS = "generating_tts"      # Turkish TTS generation
    DETECTING_FACES = "detecting_faces"    # Face detection analysis
    LIP_SYNCING = "lip_syncing"           # Wav2Lip processing
    ENHANCING_QUALITY = "enhancing_quality" # Real-ESRGAN enhancement
    OPTIMIZING = "optimizing"             # Final video optimization
    COMPLETED = "completed"               # Successfully finished
    FAILED = "failed"                     # Processing failed
    CANCELLED = "cancelled"               # User cancelled
```

## Relationships

### Primary Workflow
```
VideoProcessingState (1) ←→ (1) SyncQualityMetrics
VideoProcessingState (1) ←→ (*) FaceDetectionResult
```

### Data Flow
1. **Input**: VideoProcessingState created with original_video_path and audio_path
2. **Face Detection**: Multiple FaceDetectionResult entities created per video
3. **Lip Sync Processing**: SyncQualityMetrics generated for quality validation
4. **Output**: VideoProcessingState updated with final results and metrics

## Domain Rules

### Quality Validation Rules
1. **Professional Quality Requirements**:
   - sync_loss ≤ 0.15 AND confidence_score ≥ 0.8
   - At least 80% of frames must have suitable face detection
   - Processing time should be ≤ 30 seconds per minute of video

2. **Fallback Strategies**:
   - If face detection fails on >50% frames → Use OpenCV fallback
   - If sync_loss > 0.3 → Retry with different model or return non-synced version
   - If GPU processing fails → Graceful CPU fallback

3. **User Experience Rules**:
   - Progress updates every 2 seconds minimum
   - ETA calculation updated with each significant milestone
   - Turkish status messages for user interface

### Error Handling Rules
1. **Retry Logic**:
   - Max 3 retries for transient failures
   - Exponential backoff between retries
   - Different retry strategies per processing stage

2. **Quality Degradation**:
   - If professional quality not achievable → Fall back to "good" quality
   - If "good" quality not achievable → Fall back to "acceptable"
   - If "acceptable" not achievable → Return error with explanation

## Integration Points

### Existing Services Integration
- **DubbingService**: Uses VideoProcessingState for status tracking
- **LipSyncEngine**: Produces SyncQualityMetrics and consumes FaceDetectionResult
- **VideoService**: Updates VideoProcessingState during processing
- **TTSService**: Coordinates with VideoProcessingState for audio generation

### Database Schema (Optional Future Enhancement)
```sql
-- For persistent storage if needed in future
CREATE TABLE video_processing_state (
    task_id VARCHAR(36) PRIMARY KEY,
    status VARCHAR(20) NOT NULL,
    progress DECIMAL(5,4) NOT NULL,
    -- ... other fields
);

CREATE TABLE sync_quality_metrics (
    task_id VARCHAR(36) REFERENCES video_processing_state(task_id),
    sync_loss DECIMAL(6,4) NOT NULL,
    confidence_score DECIMAL(6,4) NOT NULL,
    -- ... other fields
);
```

---

## Implementation Notes

### Performance Considerations
- FaceDetectionResult list should be processed in chunks for large videos
- SyncQualityMetrics calculation should be optimized for real-time feedback
- VideoProcessingState updates should be atomic to prevent race conditions

### Memory Management
- Large FaceDetectionResult lists should be paginated or stored efficiently
- Temporary processing data should be cleaned up after completion
- GPU memory should be monitored during SyncQualityMetrics calculation

### User Experience
- All status messages should be in Turkish for user interface
- Progress calculation should be smooth and predictable
- Error messages should be user-friendly and actionable

This data model supports the user's requirement for "mükemmel bir uyum" (perfect harmony) between original and dubbed content through comprehensive quality metrics and professional-grade processing state management.