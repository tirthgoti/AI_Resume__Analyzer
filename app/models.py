from sqlalchemy import Column, Integer, String, Text, Float
from .database import Base

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    resume_text = Column(Text, nullable=False)
    extracted_skills = Column(Text, nullable=True)
    education = Column(Text, nullable=True)
    experience = Column(Text, nullable=True)
    ats_score = Column(Float, nullable=True)
    missing_skills = Column(Text, nullable=True)
    matched_skills = Column(Text, nullable=True)   # NEW