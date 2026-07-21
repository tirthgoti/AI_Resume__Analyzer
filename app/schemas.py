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
    matched_skills: Optional[str]   # NEW

    class Config:
        from_attributes = True

class AnalyzeRequest(BaseModel):
    job_description: str

class AnalyzeResponse(BaseModel):
    candidate_id: int
    name: Optional[str]
    ats_score: float
    skills_score: float
    experience_score: float
    education_score: float
    matched_skills: List[str]
    missing_skills: List[str]

class SuggestionsResponse(BaseModel):
    candidate_id: int
    suggestions: List[str]