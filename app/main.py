import os
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import Base, engine, SessionLocal
from .models import Candidate
from .schemas import CandidateResponse
from .parser import extract_text_from_pdf, load_skills, extract_skills, extract_education, extract_experience
from .scorer import calculate_ats_score, skill_gap_analysis
from .utils import extract_email, extract_phone, extract_name

app = FastAPI(title="AI Resume Analyzer")

Base.metadata.create_all(bind=engine)

if not os.path.exists("resumes"):
    os.makedirs("resumes")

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

@app.post("/analyze/{candidate_id}")
def analyze_candidate(candidate_id: int, job_description: str, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    score = calculate_ats_score(candidate.resume_text, job_description)
    matched, missing = skill_gap_analysis(candidate.resume_text, job_description, skills_list)

    candidate.ats_score = score
    candidate.missing_skills = ", ".join(missing)
    db.commit()

    return {
        "candidate_id": candidate.id,
        "name": candidate.name,
        "ats_score": score,
        "matched_skills": matched,
        "missing_skills": missing
    }

@app.get("/candidate/{candidate_id}", response_model=CandidateResponse)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate