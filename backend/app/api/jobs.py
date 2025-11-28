from fastapi import APIRouter
from app.storage import JobStore

router = APIRouter()
store = JobStore()

@router.get("/jobs/{job_id}/status")
async def job_status(job_id: str):
    return store.get_job(job_id)
