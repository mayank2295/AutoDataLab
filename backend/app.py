from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import pandas as pd
from uuid import uuid4
from pathlib import Path
from ydata_profiling import ProfileReport

app = FastAPI()
BASE = Path(__file__).parent
UPLOADS = BASE / "uploads"
ARTIFACTS = BASE / "artifacts"
UPLOADS.mkdir(exist_ok=True)
ARTIFACTS.mkdir(exist_ok=True)

@app.post("/api/v1/upload")
async def upload(file: UploadFile = File(...)):
    job_id = str(uuid4())
    filename = UPLOADS / f"{job_id}__{file.filename}"
    content = await file.read()
    filename.write_bytes(content)

    # Simple synchronous processing (MVP)
    df = pd.read_csv(filename)
    df = df.drop_duplicates()
    cleaned = ARTIFACTS / f"{job_id}_cleaned.csv"
    df.to_csv(cleaned, index=False)

    # Create html profile
    profile = ProfileReport(df, title="AutoDataLab Report", minimal=True)
    report_path = ARTIFACTS / f"{job_id}_report.html"
    profile.to_file(report_path)

    result = {
        "job_id": job_id,
        "report_url": f"/artifacts/{report_path.name}",
        "cleaned_csv": f"/artifacts/{cleaned.name}",
        "summary": {"rows": len(df), "columns": df.shape[1]}
    }
    return JSONResponse(result)

# Serve artifacts during dev
app.mount("/artifacts", StaticFiles(directory=ARTIFACTS), name="artifacts")