from __future__ import annotations

import io
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

load_dotenv()

from .grounding import check_grounding  # noqa: E402  (load .env before reading provider settings)
from .llm import LLMError  # noqa: E402
from .scoring import compute_keyword_match_score  # noqa: E402
from .tailor import VARIANTS, as_text, tailor  # noqa: E402

app = FastAPI(title="AI Resume Tailor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    pdf_reader = PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in pdf_reader.pages]
    return "\n".join(pages).strip()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/tailor")
async def tailor_resume(
    job_description: str = Form(...),
    resume_text: str = Form(""),
    resume_file: UploadFile | None = File(default=None),
    variant: str = Form("revise"),
    check: bool = Form(True),
) -> dict[str, Any]:
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")
    if variant not in VARIANTS:
        raise HTTPException(status_code=400, detail=f"variant must be one of {VARIANTS}.")

    final_resume_text = resume_text.strip()

    if resume_file is not None:
        raw_file = await resume_file.read()
        if not raw_file:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        if resume_file.filename and resume_file.filename.lower().endswith(".pdf"):
            final_resume_text = extract_text_from_pdf(raw_file)
        else:
            final_resume_text = raw_file.decode("utf-8", errors="ignore").strip()

    if not final_resume_text:
        raise HTTPException(
            status_code=400,
            detail="Provide resume text or upload a .txt/.pdf file.",
        )

    score, missing_skills = compute_keyword_match_score(final_resume_text, job_description)

    try:
        tailored = tailor(final_resume_text, job_description, variant=variant)
        flagged: list[str] = []
        if check:
            grounding = check_grounding(final_resume_text, as_text(tailored))
            flagged = [c["claim"] for c in grounding["claims"] if not c["supported"]]
    except LLMError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "ats_keyword_match_score": score,
        "missing_skills_and_requirements": missing_skills,
        "tailored_summary": tailored["tailored_summary"],
        "tailored_core_capabilities": tailored["tailored_core_capabilities"],
        "tailoring_notes": tailored["notes"],
        "variant": variant,
        "unsupported_claims": flagged,
    }
