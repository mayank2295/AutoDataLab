from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.core.config import settings
from minio import Minio
import io

router = APIRouter()

# MinIO client
minio_client = Minio(
    endpoint=settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ACCESS_KEY,
    secret_key=settings.MINIO_SECRET_KEY,
    secure=False
)

@router.get("/artifacts/{job_id}/{filename}")
async def get_artifact(job_id: str, filename: str):
    """Proxy endpoint to serve artifacts from MinIO"""
    try:
        object_name = f"{job_id}/{filename}"
        
        # Get object from MinIO
        response = minio_client.get_object(settings.MINIO_BUCKET, object_name)
        
        # Determine content type
        content_type = "text/html" if filename.endswith(".html") else "text/csv"
        
        # Stream the file
        return StreamingResponse(
            io.BytesIO(response.read()),
            media_type=content_type,
            headers={
                "Content-Disposition": f'inline; filename="{filename}"' if filename.endswith(".html") else f'attachment; filename="{filename}"'
            }
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Artifact not found: {str(e)}")
