from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .parser import extract_skills

def calculate_ats_score(resume_text: str, job_description: str) -> float:
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform([resume_text, job_description])
    score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    return round(score * 100, 2)

def skill_gap_analysis(resume_text: str, job_description: str, skills_list):
    resume_skills = set(extract_skills(resume_text, skills_list))
    jd_skills = set(extract_skills(job_description, skills_list))
    missing = sorted(list(jd_skills - resume_skills))
    matched = sorted(list(jd_skills & resume_skills))
    return matched, missing