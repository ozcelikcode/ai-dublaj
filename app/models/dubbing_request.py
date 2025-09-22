from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum

class DubbingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class DubbingRequest(BaseModel):
    youtube_url: HttpUrl
    voice_type: Optional[str] = "female"
    quality: Optional[str] = "high"

class DubbingResponse(BaseModel):
    task_id: str
    status: DubbingStatus
    message: str
    progress: Optional[float] = 0.0
    error_message: Optional[str] = None
    output_file: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class TaskStatus(BaseModel):
    task_id: str
    status: DubbingStatus
    progress: float
    current_step: str
    error_message: Optional[str] = None
    output_file: Optional[str] = None
    created_at: datetime
    updated_at: datetime