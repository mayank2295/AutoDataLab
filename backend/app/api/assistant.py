from fastapi import APIRouter, Body, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
from app.storage import JobStore
from app.llm_client import call_llm_for_actions, default_auto_prompt
from app.worker.tasks import apply_ai_actions
from app.worker.actions import apply_actions_to_dataframe
from app.core.config import settings
from app.models.assistant_log import AssistantLog
import pandas as pd
import tempfile
import uuid
from pathlib import Path
from minio import Minio
from ydata_profiling import ProfileReport
import redis
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
store = JobStore()

# Initialize assistant logging
redis_client = redis.from_url(settings.CELERY_BROKER_URL)
assistant_log = AssistantLog(redis_client)

# MinIO client for preview uploads
minio_client = Minio(
    endpoint=settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=False
)

class AssistantRequest(BaseModel):
    job_id: str
    prompt: Optional[str] = None  # None triggers auto-analyze mode
    consent_send_sample: bool = False
    sample_size: int = 20
    preview: bool = True  # Generate preview of actions
    auto_apply: bool = False  # Auto-enqueue actions without confirmation

class AssistantResponse(BaseModel):
    explanation: str
    actions: List[Dict[str, Any]]
    preview_report_url: Optional[str] = None
    preview_cleaned_csv: Optional[str] = None
    enqueued: Optional[bool] = False
    apply_job_id: Optional[str] = None
    log_id: Optional[str] = None

@router.post("/assistant", response_model=AssistantResponse)
async def assistant(req: AssistantRequest = Body(...)):
    # Fetch job info to build context
    job = store.get_job(req.job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    # Get dataset path
    dataset_path = job.get("dataset_path")
    if not dataset_path:
        raise HTTPException(400, "Job does not have dataset path available")

    # Build context: schema, summary, sample rows
    try:
        df = pd.read_csv(dataset_path)
        
        # Get schema information
        schema = {
            "columns": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "shape": df.shape
        }
        
        # Get summary statistics
        summary = {
            "rows": len(df),
            "columns": len(df.columns),
            "missing_counts": {k: int(v) for k, v in df.isnull().sum().to_dict().items()},
            "missing_percentage": {k: float(v/len(df)*100) for k, v in df.isnull().sum().to_dict().items()},
            "numeric_summary": {k: {kk: float(vv) if not pd.isna(vv) else None for kk, vv in v.items()} 
                               for k, v in df.describe().to_dict().items()} if len(df.select_dtypes(include='number').columns) > 0 else {}
        }
        
        context = {"schema": schema, "summary": summary}
        
        # Only include sample rows if user consented
        if req.consent_send_sample:
            sample_df = df.head(req.sample_size)
            context["sample_rows"] = sample_df.to_dict(orient="records")
        
    except Exception as e:
        raise HTTPException(500, f"Failed to read dataset: {str(e)}")

    # Log the request for audit
    log_id = assistant_log.log_request(
        job_id=req.job_id,
        user_id=None,  # Add user authentication later
        prompt=req.prompt,
        context_sent=context,
        consent_sample=req.consent_send_sample
    )

    # Determine prompt: use provided or auto-analyze
    prompt = req.prompt if req.prompt and req.prompt.strip() else default_auto_prompt(context)
    
    # Call LLM to get structured actions
    try:
        llm_result = call_llm_for_actions(prompt=prompt, context=context)
    except Exception as e:
        logger.error(f"LLM call failed: {str(e)}")
        raise HTTPException(500, f"LLM call failed: {str(e)}")

    # Validate llm_result has actions
    if "actions" not in llm_result:
        raise HTTPException(500, "LLM did not return valid actions")

    actions = llm_result["actions"]
    explanation = llm_result.get("explanation", "")
    
    response_payload = {
        "explanation": explanation,
        "actions": actions,
        "log_id": log_id
    }

    # Log the response
    assistant_log.log_response(log_id, explanation, actions)

    # Preview: Run actions on temporary copy and generate preview artifacts
    if req.preview and actions:
        try:
            logger.info(f"Generating preview for {len(actions)} actions...")
            
            # Apply actions to get transformed dataframe
            df_transformed, execution_log = apply_actions_to_dataframe(df.copy(), actions)
            
            # Save transformed data to temp file
            tmp_dir = tempfile.mkdtemp()
            preview_csv_path = Path(tmp_dir) / f"preview_{uuid.uuid4().hex}.csv"
            df_transformed.to_csv(preview_csv_path, index=False)
            
            # Generate minimal profile report for preview
            profile = ProfileReport(df_transformed, title="Preview Report", minimal=True)
            preview_report_path = Path(tmp_dir) / f"preview_report_{uuid.uuid4().hex}.html"
            profile.to_file(preview_report_path)
            
            # Upload preview artifacts to MinIO
            bucket = settings.MINIO_BUCKET
            if not minio_client.bucket_exists(bucket):
                try:
                    minio_client.make_bucket(bucket)
                except Exception:
                    pass
            
            preview_prefix = f"{req.job_id}/preview/{uuid.uuid4().hex}"
            report_obj = f"{preview_prefix}/report.html"
            csv_obj = f"{preview_prefix}/cleaned.csv"
            
            minio_client.fput_object(bucket, report_obj, str(preview_report_path))
            minio_client.fput_object(bucket, csv_obj, str(preview_csv_path))
            
            # Use backend proxy URLs for consistent access
            report_url = f"http://localhost:8000/api/v1/artifacts/{req.job_id}/preview/{uuid.uuid4().hex}/report.html"
            csv_url = f"http://localhost:8000/api/v1/artifacts/{req.job_id}/preview/{uuid.uuid4().hex}/cleaned.csv"
            
            response_payload["preview_report_url"] = f"http://localhost:9000/{bucket}/{report_obj}"
            response_payload["preview_cleaned_csv"] = f"http://localhost:9000/{bucket}/{csv_obj}"
            
            logger.info(f"Preview generated successfully")
            
        except Exception as e:
            logger.error(f"Preview generation failed: {str(e)}")
            response_payload["explanation"] += f"\n\n(Preview generation failed: {str(e)})"

    # Auto-apply: Enqueue worker task if requested
    if req.auto_apply and actions:
        try:
            logger.info(f"Auto-applying {len(actions)} actions for job {req.job_id}")
            
            # Enqueue Celery task
            apply_ai_actions.delay(req.job_id, actions, "assistant-auto-apply")
            
            response_payload["enqueued"] = True
            response_payload["apply_job_id"] = req.job_id
            
            # Log approval
            assistant_log.log_approval(log_id, approved=True, applied=True, apply_job_id=req.job_id)
            
            logger.info(f"Actions enqueued successfully")
            
        except Exception as e:
            logger.error(f"Auto-apply failed: {str(e)}")
            response_payload["enqueued"] = False
            response_payload["explanation"] += f"\n\n(Auto-apply failed to enqueue: {str(e)})"

    return response_payload


class ApplyRequest(BaseModel):
    job_id: str
    actions: List[Dict[str, Any]]
    run_name: Optional[str] = "assistant-run"

@router.post("/assistant/apply")
async def assistant_apply(req: ApplyRequest):
    # Validate job exists
    job = store.get_job(req.job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    # Validate actions structure (whitelist)
    allowed_types = {"drop_columns", "impute", "cast", "encode", "scale", "feature_engineer", "train_model"}
    for a in req.actions:
        if a.get("type") not in allowed_types:
            raise HTTPException(400, f"Action type not allowed: {a.get('type')}")

    # Enqueue worker task to apply actions
    logger.info(f"Manually applying {len(req.actions)} actions for job {req.job_id}")
    apply_ai_actions.delay(req.job_id, req.actions, req.run_name)
    
    # Log manual approval in assistant log
    # Find latest log for this job and mark as approved
    try:
        history = assistant_log.get_history(req.job_id, limit=1)
        if history:
            assistant_log.log_approval(history[0]["log_id"], approved=True, applied=True, apply_job_id=req.job_id)
    except Exception as e:
        logger.error(f"Failed to log approval: {e}")
    
    return {"enqueued": True, "job_id": req.job_id, "message": "AI actions are being applied"}


@router.get("/assistant/history/{job_id}")
async def assistant_history(job_id: str, limit: int = 10):
    """Get assistant interaction history for a job."""
    try:
        history = assistant_log.get_history(job_id, limit=limit)
        return {"job_id": job_id, "history": history}
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        return {"job_id": job_id, "history": []}
