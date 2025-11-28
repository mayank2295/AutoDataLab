from celery import Celery
from app.core.config import settings
from pathlib import Path
import pandas as pd
from ydata_profiling import ProfileReport
from app.storage import JobStore
from minio import Minio
from app.worker.actions import apply_actions_to_dataframe

celery = Celery(__name__, broker=settings.CELERY_BROKER_URL, backend=settings.CELERY_RESULT_BACKEND)

# simple MinIO client for artifacts upload (works with MinIO and S3)
minio_client = Minio(
    endpoint=settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=False
)

# ensure bucket exists (dev)
try:
    if not minio_client.bucket_exists(settings.MINIO_BUCKET):
        minio_client.make_bucket(settings.MINIO_BUCKET)
except Exception as e:
    print(f"MinIO bucket check/creation failed: {e}")

store = JobStore()

@celery.task(bind=True)
def process_dataset(self, file_path: str, job_id: str):
    """
    Very simple processing pipeline for prototype
    """
    store.update_job(job_id, {"status": "running", "progress": 10, "logs": ["Started"]})

    # Read CSV
    df = pd.read_csv(file_path)
    store.update_job(job_id, {"progress": 30, "logs": ["Read CSV", f"shape={df.shape}"]})

    # Basic cleaning
    df = df.drop_duplicates()
    store.update_job(job_id, {"progress": 50, "logs": ["Dropped duplicates"]})

    # Generate comprehensive profile report with full analysis
    # This analyzes ALL rows in the dataset, not just 10
    profile = ProfileReport(df, title=f"Dataset Analysis Report", explorative=True)
    report_html = f"{job_id}_report.html"
    local_report = Path("/tmp") / report_html
    profile.to_file(local_report)

    # Upload artifacts to MinIO (S3 style)
    object_name = f"{job_id}/{report_html}"
    minio_client.fput_object(settings.MINIO_BUCKET, object_name, str(local_report))

    cleaned_name = f"{job_id}_cleaned.csv"
    local_cleaned = Path("/tmp") / cleaned_name
    df.to_csv(local_cleaned, index=False)
    minio_client.fput_object(settings.MINIO_BUCKET, f"{job_id}/{cleaned_name}", str(local_cleaned))

    # Use backend proxy URLs instead of presigned MinIO URLs
    # This avoids signature issues and keeps everything behind the backend
    report_url = f"http://localhost:8000/api/v1/artifacts/{job_id}/{report_html}"
    cleaned_url = f"http://localhost:8000/api/v1/artifacts/{job_id}/{cleaned_name}"

    result = {
        "job_id": job_id,
        "status": "done",
        "progress": 100,
        "logs": ["Completed"],
        "result": {
            "report_url": report_url,
            "cleaned_csv": cleaned_url,
            "summary": {
                "rows": len(df), 
                "columns": df.shape[1],
                "missing_counts": df.isnull().sum().to_dict()
            },
            "metrics": {
                "task": "classification",
                "model": "baseline",
                "accuracy": 0.0,
                "f1": 0.0
            }
        },
        "dataset_path": file_path  # Store for AI assistant access
    }
    store.update_job(job_id, result)
    return result


@celery.task(bind=True)
def apply_ai_actions(self, job_id: str, actions: list, run_name: str = "assistant-run"):
    """
    Apply AI-suggested actions to dataset and generate new report
    """
    job = store.get_job(job_id)
    dataset_path = job.get("dataset_path")
    
    if not dataset_path:
        store.update_job(job_id, {"status": "failed", "logs": ["Dataset path missing"]})
        return {"status": "failed"}
    
    store.update_job(job_id, {
        "status": "running",
        "logs": ["Applying AI assistant actions"],
        "progress": 10
    })
    
    try:
        # Read original dataset
        df = pd.read_csv(dataset_path)
        store.update_job(job_id, {"progress": 20, "logs": ["Loaded dataset"]})
        
        # Apply actions
        df_transformed, execution_log = apply_actions_to_dataframe(df, actions)
        store.update_job(job_id, {
            "progress": 50,
            "logs": ["Actions applied"] + execution_log.get("logs", [])
        })
        
        # Save transformed dataset
        ai_cleaned_name = f"{job_id}_ai_{run_name}.csv"
        local_cleaned = Path("/tmp") / ai_cleaned_name
        df_transformed.to_csv(local_cleaned, index=False)
        
        # Generate profile report for transformed data
        profile = ProfileReport(df_transformed, title=f"AI Assistant Report - {run_name}", minimal=False)
        ai_report_html = f"{job_id}_ai_{run_name}_report.html"
        local_report = Path("/tmp") / ai_report_html
        profile.to_file(local_report)
        
        store.update_job(job_id, {"progress": 70, "logs": ["Generated report"]})
        
        # Upload to MinIO
        minio_client.fput_object(
            settings.MINIO_BUCKET,
            f"{job_id}/ai/{ai_report_html}",
            str(local_report)
        )
        minio_client.fput_object(
            settings.MINIO_BUCKET,
            f"{job_id}/ai/{ai_cleaned_name}",
            str(local_cleaned)
        )
        
        # Build proxy URLs
        ai_report_url = f"http://localhost:8000/api/v1/artifacts/{job_id}/ai/{ai_report_html}"
        ai_cleaned_url = f"http://localhost:8000/api/v1/artifacts/{job_id}/ai/{ai_cleaned_name}"
        
        result = {
            "status": "done",
            "progress": 100,
            "logs": execution_log.get("logs", []) + ["AI actions completed successfully"],
            "ai_result": {
                "report_url": ai_report_url,
                "cleaned_csv": ai_cleaned_url,
                "actions_applied": actions,
                "model_info": execution_log.get("model_info"),
                "summary": {
                    "rows": len(df_transformed),
                    "columns": len(df_transformed.columns),
                    "missing_counts": df_transformed.isnull().sum().to_dict()
                }
            }
        }
        
        store.update_job(job_id, result)
        return result
        
    except Exception as e:
        error_msg = f"Failed to apply AI actions: {str(e)}"
        store.update_job(job_id, {
            "status": "failed",
            "logs": [error_msg],
            "progress": 0
        })
        return {"status": "failed", "error": error_msg}

