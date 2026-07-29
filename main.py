"""
main.py
-------
FastAPI backend tying together Phase 1 (CrewAI resume generation),
Phase 2 (React UI integration) and Phase 3 (AI job search).

Run:
    uvicorn main:app --reload --port 8000

Endpoints:
    POST /generate-resume   - multipart form (student_profile, job_description
                               as .txt files OR raw text fields) -> resume,
                               ATS report, improvement plan.
    GET  /search-jobs       - query params: query, location, experience ->
                               ranked LinkedIn-style job list.
    POST /export            - {"content": "...markdown...", "format": "pdf"|"docx"}
                               -> downloadable file.
    GET  /download/{name}   - fetch a previously generated file from output/.
    GET  /health            - simple health check.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from crew import generate_resume_package, OUTPUT_DIR
from job_search import rank_and_filter_jobs
from export_utils import markdown_resume_to_docx, markdown_resume_to_pdf

app = FastAPI(title="AI Resume Builder API", version="1.0.0")

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def _read_text(file: Optional[UploadFile], raw_text: Optional[str], field_name: str) -> str:
    if file is not None:
        content = await file.read()
        return content.decode("utf-8", errors="ignore")
    if raw_text:
        return raw_text
    raise HTTPException(status_code=400, detail=f"Missing {field_name}: upload a file or provide text.")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate-resume")
async def generate_resume(
    student_profile_file: Optional[UploadFile] = File(None),
    job_description_file: Optional[UploadFile] = File(None),
    student_profile_text: Optional[str] = Form(None),
    job_description_text: Optional[str] = Form(None),
):
    """Phase 1 + Phase 2 integration point. Accepts either uploaded .txt files
    or raw text fields for the student profile / job description."""
    profile = await _read_text(student_profile_file, student_profile_text, "student profile")
    jd = await _read_text(job_description_file, job_description_text, "job description")

    try:
        result = generate_resume_package(profile, jd)
    except Exception as exc:  # surfaced to the UI as a readable error
        raise HTTPException(status_code=500, detail=f"Resume generation failed: {exc}")

    return JSONResponse(result)


class ExportRequest(BaseModel):
    content: str
    format: str  # "pdf" | "docx"
    filename: Optional[str] = None


@app.post("/export")
def export_resume(req: ExportRequest):
    fmt = req.format.lower()
    if fmt not in ("pdf", "docx"):
        raise HTTPException(status_code=400, detail="format must be 'pdf' or 'docx'")

    filename = req.filename or f"resume.{fmt}"
    if fmt == "docx":
        path = markdown_resume_to_docx(req.content, filename)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    else:
        path = markdown_resume_to_pdf(req.content, filename)
        media_type = "application/pdf"

    return FileResponse(path, media_type=media_type, filename=path.name)


@app.get("/download/{filename}")
def download_file(filename: str):
    path: Path = OUTPUT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, filename=path.name)


@app.get("/search-jobs")
def search_jobs(
    query: str = Query(..., description="Search text - normally the resume or job title"),
    location: Optional[str] = Query(None),
    experience: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=50),
):
    """Phase 3: ranked, filterable LinkedIn-style job search."""
    jobs = rank_and_filter_jobs(query=query, resume_or_jd_text=query,
                                 location=location, experience=experience, limit=limit)
    return {"count": len(jobs), "jobs": jobs}
