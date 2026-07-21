from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .parser import extract_skills

def text_similarity(a: str, b: str) -> float:
    if not a.strip() or not b.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform([a, b])
    sim = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    return float(sim)

def skill_gap_analysis(resume_text: str, job_description: str, skills_list):
    resume_skills = set(extract_skills(resume_text, skills_list))
    jd_skills = set(extract_skills(job_description, skills_list))
    missing = sorted(list(jd_skills - resume_skills))
    matched = sorted(list(jd_skills & resume_skills))
    return matched, missing, resume_skills, jd_skills

def calculate_weighted_ats_score(
    resume_text: str,
    job_description: str,
    skills_list,
    experience_text: str = "",
    education_text: str = ""
):
    matched, missing, resume_skills, jd_skills = skill_gap_analysis(resume_text, job_description, skills_list)

    # component scores in range 0..1
    skills_score_raw = (len(matched) / len(jd_skills)) if len(jd_skills) else 0.0
    experience_score_raw = text_similarity(experience_text or resume_text, job_description)
    education_score_raw = text_similarity(education_text or resume_text, job_description)

    final_score = (
        0.50 * skills_score_raw +
        0.30 * experience_score_raw +
        0.20 * education_score_raw
    ) * 100

    return {
        "ats_score": round(final_score, 2),
        "skills_score": round(skills_score_raw * 100, 2),
        "experience_score": round(experience_score_raw * 100, 2),
        "education_score": round(education_score_raw * 100, 2),
        "matched_skills": matched,
        "missing_skills": missing
    }