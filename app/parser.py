import pdfplumber
import spacy
import re

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(pdf_path: str) -> str:
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
            text += "\n"
    return text

def load_skills(skills_file="data/skills_master.txt"):
    with open(skills_file, "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]

def extract_skills(text: str, skills_list):
    text_lower = text.lower()
    found = set()
    for skill in skills_list:
        # exact word boundary matching
        if re.search(rf"\b{re.escape(skill)}\b", text_lower):
            found.add(skill)
    return sorted(found)

def extract_education(text: str):
    edu_keywords = ["b.tech", "bachelor", "master", "m.tech", "phd", "mba", "b.sc", "m.sc"]
    lines = text.split("\n")
    edu_lines = [line for line in lines if any(k in line.lower() for k in edu_keywords)]
    return " | ".join(edu_lines[:5]) if edu_lines else None

def extract_experience(text: str):
    exp_keywords = ["experience", "worked", "intern", "developer", "engineer"]
    lines = text.split("\n")
    exp_lines = [line for line in lines if any(k in line.lower() for k in exp_keywords)]
    return " | ".join(exp_lines[:8]) if exp_lines else None