from pydantic import BaseModel
from typing import Optional, List

class CandidateResponse(BaseModel):
    id: int
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    extracted_skills: Optional[str]
    education: Optional[str]
    experience: Optional[str]
    ats_score: Optional[float]
    missing_skills: Optional[str]

    class Config:
        from_attributes = True

class ScoreRequest(BaseModel):
    resume_text: str
    job_description: str