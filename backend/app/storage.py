# Shared job store using Redis for backend and worker communication
from typing import Dict, Any
import redis
import json
from app.core.config import settings

class JobStore:
    def __init__(self):
        # Use Redis for shared state between backend and worker
        self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

    def get_job(self, job_id: str):
        data = self.redis_client.get(f"job:{job_id}")
        if data:
            return json.loads(data)
        return {
            "job_id": job_id, 
            "status": "queued", 
            "progress": 0, 
            "logs": []
        }

    def update_job(self, job_id: str, payload: Dict[str, Any]):
        existing = self.get_job(job_id)
        existing.update(payload)
        self.redis_client.set(f"job:{job_id}", json.dumps(existing))
        # Set expiration to 7 days
        self.redis_client.expire(f"job:{job_id}", 604800)
