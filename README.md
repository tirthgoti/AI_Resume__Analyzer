# AI Resume Analyzer

A Streamlit frontend for uploading PDF resumes, comparing them with job descriptions, and viewing ATS-style analysis. It communicates with a FastAPI backend.

## Features

- Upload a PDF resume.
- Analyze skills, experience, and education against a job description.
- View matched and missing skills.
- Generate and download a PDF report.

## Run locally

```bash
pip install -r requirements.txt
streamlit run frontend.py
```

Set `API_BASE_URL` to the backend URL when it is not running at `http://localhost:8000`.
