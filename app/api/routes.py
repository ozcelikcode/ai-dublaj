from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from typing import Dict, Any
import os
import uuid
from pathlib import Path

from app.services.dubbing_service import DubbingService
from app.models.dubbing_request import DubbingRequest, DubbingStatus

router = APIRouter()
dubbing_service = DubbingService()

@router.post("/dub")
async def create_dubbing(request: DubbingRequest, background_tasks: BackgroundTasks):
    try:
        task_id = str(uuid.uuid4())
        
        background_tasks.add_task(
            dubbing_service.process_dubbing,
            task_id=task_id,
            youtube_url=request.youtube_url
        )
        
        return {
            "task_id": task_id,
            "status": "processing",
            "message": "Dublaj işlemi başlatıldı"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{task_id}")
async def get_status(task_id: str):
    try:
        status = dubbing_service.get_status(task_id)
        if not status:
            raise HTTPException(status_code=404, detail="Task not found")
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/download/{task_id}")
async def download_file(task_id: str):
    try:
        file_path = dubbing_service.get_output_file(task_id)
        if not file_path or not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=file_path,
            filename=f"dubbed_video_{task_id}.mp4",
            media_type="video/mp4"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/task/{task_id}")
async def delete_task(task_id: str):
    try:
        dubbing_service.cleanup_task(task_id)
        return {"message": "Task cleaned up successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))