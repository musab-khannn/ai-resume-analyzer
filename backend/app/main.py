from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.advisor import suggest
from app.config import settings
from app.parsing import UnsupportedFileError, extract_text
from app.scoring import analyze_match
from app.skills import extract_skills, group_by_category

app = FastAPI(
    title="AI Resume Analyzer API",
    version="0.5.0",
    description="Scores a resume against a job description and suggests improvements.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok", "version": app.version}


async def read_resume(file: UploadFile) -> str:
    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File is larger than {settings.max_upload_mb} MB.")
    try:
        text = extract_text(file.filename or "", data)
    except UnsupportedFileError as exc:
        raise HTTPException(415, str(exc)) from exc
    except Exception as exc:  # corrupt or encrypted files
        raise HTTPException(422, "Could not read this file. Is it a valid document?") from exc
    if not text:
        raise HTTPException(422, "No text found. Scanned (image-only) PDFs are not supported yet.")
    return text


@app.post("/api/parse", tags=["resume"])
async def parse_resume(file: UploadFile = File(...)) -> dict:
    """Extract plain text from an uploaded resume."""
    text = await read_resume(file)
    return {"filename": file.filename, "characters": len(text), "text": text}


class TextIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)


@app.post("/api/skills", tags=["resume"])
def detect_skills(body: TextIn) -> dict:
    """Detect known skills in any text (resume or job description)."""
    skills = extract_skills(body.text)
    return {
        "count": len(skills),
        "skills": [s.name for s in skills],
        "by_category": group_by_category(skills),
    }


@app.post("/api/analyze", tags=["resume"])
async def analyze(file: UploadFile = File(...), job_description: str = Form(...)) -> dict:
    """Score an uploaded resume against a job description."""
    if not job_description.strip():
        raise HTTPException(422, "Job description is empty.")
    resume_text = await read_resume(file)
    result = analyze_match(resume_text, job_description)
    return {**result.to_dict(), "advice": suggest(resume_text, job_description, result)}
