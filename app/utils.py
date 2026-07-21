import re

def extract_email(text: str):
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else None

def extract_phone(text: str):
    match = re.search(r"(\+?\d[\d\-\s]{8,}\d)", text)
    return match.group(0) if match else None

def extract_name(text: str):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return lines[0] if lines else None