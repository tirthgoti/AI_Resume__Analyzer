import os
from fastapi.responses import FileResponse
from fpdf import FPDF
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine, SessionLocal
from .models import Candidate
from .schemas import (
    CandidateResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    SuggestionsResponse
)
from .parser import (
    extract_text_from_pdf,
    load_skills,
    extract_skills,
    extract_education,
    extract_experience
)
from .scorer import calculate_weighted_ats_score
from .utils import extract_email, extract_phone, extract_name

app = FastAPI(title="AI Resume Analyzer")

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if not os.path.exists("resumes"):
    os.makedirs("resumes")

if not os.path.exists("reports"):
    os.makedirs("reports")

skills_list = load_skills()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def health():
    return {"message": "AI Resume Analyzer API is running"}


@app.post("/upload_resume", response_model=CandidateResponse)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    file_path = f"resumes/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    resume_text = extract_text_from_pdf(file_path)
    name = extract_name(resume_text)
    email = extract_email(resume_text)
    phone = extract_phone(resume_text)
    skills = extract_skills(resume_text, skills_list)
    education = extract_education(resume_text)
    experience = extract_experience(resume_text)

    candidate = Candidate(
        name=name,
        email=email,
        phone=phone,
        resume_text=resume_text,
        extracted_skills=", ".join(skills),
        education=education,
        experience=experience
    )

    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


@app.post("/analyze/{candidate_id}", response_model=AnalyzeResponse)
def analyze_candidate(candidate_id: int, payload: AnalyzeRequest, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    result = calculate_weighted_ats_score(
        resume_text=candidate.resume_text,
        job_description=payload.job_description,
        skills_list=skills_list,
        experience_text=candidate.experience or "",
        education_text=candidate.education or ""
    )

    candidate.ats_score = result["ats_score"]
    candidate.missing_skills = ", ".join(result["missing_skills"])
    candidate.matched_skills = ", ".join(result["matched_skills"])
    db.commit()

    return {
        "candidate_id": candidate.id,
        "name": candidate.name,
        "ats_score": result["ats_score"],
        "skills_score": result["skills_score"],
        "experience_score": result["experience_score"],
        "education_score": result["education_score"],
        "matched_skills": result["matched_skills"],
        "missing_skills": result["missing_skills"]
    }


@app.get("/candidate/{candidate_id}", response_model=CandidateResponse)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


@app.get("/suggestions/{candidate_id}", response_model=SuggestionsResponse)
def get_suggestions(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    missing = []
    if candidate.missing_skills:
        missing = [s.strip() for s in candidate.missing_skills.split(",") if s.strip()]

    suggestions = []

    for skill in missing[:5]:
        suggestions.append(f"Add project or certification evidence for '{skill}'.")

    if not candidate.experience or len(candidate.experience.strip()) < 30:
        suggestions.append("Add more measurable experience points (impact, metrics, tools).")

    if not candidate.education:
        suggestions.append("Include education details (degree, university, year, CGPA).")

    if candidate.ats_score is not None and candidate.ats_score < 60:
        suggestions.append("Increase keyword alignment with job description in summary and project bullets.")
        suggestions.append("Use exact JD terms naturally in skills and experience sections.")

    if len(suggestions) == 0:
        suggestions.append("Your resume aligns well with this JD. Add quantified achievements to improve further.")

    return {
        "candidate_id": candidate.id,
        "suggestions": suggestions[:5]
    }


@app.get("/report/{candidate_id}")
def download_report(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    suggestions_resp = get_suggestions(candidate_id, db)
    suggestions = suggestions_resp["suggestions"]

    report_path = f"reports/candidate_{candidate_id}_report.pdf"

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # helper
    def safe_text(value):
        if value is None:
            return "N/A"
        return str(value).encode("latin-1", "replace").decode("latin-1")

    content_width = 190  # A4 default usable width

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(content_width, 10, "AI Resume Analyzer Report", ln=True)

    pdf.ln(3)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(content_width, 8, safe_text(f"Candidate ID: {candidate.id}"), ln=True)
    pdf.cell(content_width, 8, safe_text(f"Name: {candidate.name or 'N/A'}"), ln=True)
    pdf.cell(content_width, 8, safe_text(f"Email: {candidate.email or 'N/A'}"), ln=True)
    pdf.cell(content_width, 8, safe_text(f"Phone: {candidate.phone or 'N/A'}"), ln=True)
    pdf.cell(content_width, 8, safe_text(f"ATS Score: {candidate.ats_score if candidate.ats_score is not None else 'N/A'}"), ln=True)

    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(content_width, 8, "Matched Skills", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_x(10)
    pdf.multi_cell(content_width, 7, safe_text(candidate.matched_skills or "N/A"))

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(content_width, 8, "Missing Skills", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_x(10)
    pdf.multi_cell(content_width, 7, safe_text(candidate.missing_skills or "None"))

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(content_width, 8, "Top Suggestions", ln=True)
    pdf.set_font("Helvetica", "", 11)

    for i, s in enumerate(suggestions, 1):
        pdf.set_x(10)
        pdf.multi_cell(content_width, 7, safe_text(f"{i}. {s}"))

    pdf.output(report_path)

    return FileResponse(
        path=report_path,
        media_type="application/pdf",
        filename=f"candidate_{candidate_id}_report.pdf"
    )