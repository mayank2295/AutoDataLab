from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import upload, jobs, artifacts, assistant
from app.core.config import settings
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(title="AutoDataLab API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api/v1")
app.include_router(jobs.router, prefix="/api/v1")
app.include_router(artifacts.router, prefix="/api/v1")
app.include_router(assistant.router, prefix="/api/v1")

# For dev: serve a local artifacts mount (optional)
ARTIFACTS_DIR = os.path.join(os.getcwd(), "artifacts")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)
app.mount("/artifacts", StaticFiles(directory=ARTIFACTS_DIR), name="artifacts")

@app.get("/")
async def root():
    return {"message": "AutoDataLab API", "status": "running"}
