"""
Database model for logging assistant interactions.
Tracks all AI requests, responses, and approvals for audit trail.
"""
from datetime import datetime
from typing import Optional
import json

class AssistantLog:
    """
    In-memory/Redis-backed assistant interaction log.
    For production, migrate to PostgreSQL with SQLAlchemy model.
    """
    
    def __init__(self, storage):
        self.storage = storage  # Redis client or storage backend
        
    def log_request(self, 
                   job_id: str,
                   user_id: Optional[str],
                   prompt: Optional[str],
                   context_sent: dict,
                   consent_sample: bool) -> str:
        """Log an assistant request."""
        log_id = f"assistant_log:{job_id}:{datetime.utcnow().timestamp()}"
        
        log_entry = {
            "log_id": log_id,
            "job_id": job_id,
            "user_id": user_id or "anonymous",
            "prompt": prompt or "[auto-analyze]",
            "context_keys": list(context_sent.keys()),
            "consent_sample": consent_sample,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "requested"
        }
        
        self.storage.setex(
            log_id,
            7 * 24 * 3600,  # 7 days retention
            json.dumps(log_entry)
        )
        
        return log_id
        
    def log_response(self,
                    log_id: str,
                    explanation: str,
                    actions: list,
                    preview_urls: Optional[dict] = None):
        """Log the AI response."""
        try:
            log_data = json.loads(self.storage.get(log_id) or "{}")
            log_data.update({
                "response_explanation": explanation,
                "actions_count": len(actions),
                "actions": actions,
                "preview_urls": preview_urls,
                "response_timestamp": datetime.utcnow().isoformat(),
                "status": "responded"
            })
            
            self.storage.setex(log_id, 7 * 24 * 3600, json.dumps(log_data))
        except Exception as e:
            print(f"Failed to log response: {e}")
            
    def log_approval(self,
                    log_id: str,
                    approved: bool,
                    applied: bool,
                    apply_job_id: Optional[str] = None):
        """Log user approval/rejection and application status."""
        try:
            log_data = json.loads(self.storage.get(log_id) or "{}")
            log_data.update({
                "approved": approved,
                "applied": applied,
                "apply_job_id": apply_job_id,
                "approval_timestamp": datetime.utcnow().isoformat(),
                "status": "applied" if applied else "rejected"
            })
            
            self.storage.setex(log_id, 7 * 24 * 3600, json.dumps(log_data))
        except Exception as e:
            print(f"Failed to log approval: {e}")
            
    def get_history(self, job_id: str, limit: int = 10) -> list:
        """Get assistant interaction history for a job."""
        # In production with PostgreSQL, query by job_id with proper indexing
        # For now, this is a placeholder
        pattern = f"assistant_log:{job_id}:*"
        keys = []
        
        try:
            # Redis scan pattern
            for key in self.storage.scan_iter(match=pattern, count=limit):
                log_data = json.loads(self.storage.get(key) or "{}")
                keys.append(log_data)
        except Exception:
            pass
            
        return sorted(keys, key=lambda x: x.get("timestamp", ""), reverse=True)[:limit]
