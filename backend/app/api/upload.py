from fastapi import APIRouter, UploadFile, File, HTTPException
from uuid import uuid4
from pathlib import Path
from app.worker import tasks
import shutil

router = APIRouter()

UPLOAD_DIR = Path("/tmp/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    job_id = str(uuid4())
    dest = UPLOAD_DIR / f"{job_id}__{file.filename}"
    
    # save file
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    
    # enqueue background Celery task
    tasks.process_dataset.delay(str(dest), job_id)
    
    return {"job_id": job_id, "filename": file.filename}
