import os
import requests
import streamlit as st
from requests.exceptions import RequestException

# Config
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
TIMEOUT = 40

st.set_page_config(page_title="AI Resume Analyzer", layout="centered")
st.title("📄 AI Resume Analyzer")
st.caption(f"Backend: {API_BASE}")

if "candidate_id" not in st.session_state:
    st.session_state["candidate_id"] = 1


def safe_post(url, **kwargs):
    return requests.post(url, timeout=TIMEOUT, **kwargs)


def safe_get(url, **kwargs):
    return requests.get(url, timeout=TIMEOUT, **kwargs)


# -------------------------
# 1) Upload Resume
# -------------------------
st.subheader("1) Upload Resume")
uploaded_file = st.file_uploader("Upload PDF resume", type=["pdf"])

if st.button("Upload Resume", use_container_width=True):
    if not uploaded_file:
        st.warning("Please upload a PDF file first.")
    else:
        try:
            files = {
                "file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")
            }
            res = safe_post(f"{API_BASE}/upload_resume", files=files)

            if res.status_code == 200:
                data = res.json()
                st.session_state["candidate_id"] = data["id"]
                st.success(f"Resume uploaded successfully! Candidate ID: {data['id']}")
                with st.expander("Candidate data"):
                    st.json(data)
            else:
                st.error(f"Upload failed ({res.status_code}): {res.text}")

        except RequestException as e:
            st.error(f"Cannot connect to backend. Is FastAPI running on {API_BASE}?")
            st.code(str(e))


# -------------------------
# 2) Analyze
# -------------------------
st.subheader("2) Analyze Resume vs Job Description")

cid = st.number_input(
    "Candidate ID",
    min_value=1,
    value=int(st.session_state.get("candidate_id", 1)),
    step=1
)

jd = st.text_area(
    "Paste Job Description",
    placeholder="e.g. Looking for a Python NLP Engineer with FastAPI, SQL, Docker, Git..."
)

if st.button("Analyze", use_container_width=True):
    if not jd.strip():
        st.warning("Job description is required.")
    else:
        try:
            payload = {"job_description": jd}
            res = safe_post(f"{API_BASE}/analyze/{cid}", json=payload)

            if res.status_code == 200:
                data = res.json()
                st.success("Analysis complete ✅")

                st.metric("ATS Score", f'{data["ats_score"]}%')

                c1, c2, c3 = st.columns(3)
                c1.metric("Skills Score", f'{data["skills_score"]}%')
                c2.metric("Experience Score", f'{data["experience_score"]}%')
                c3.metric("Education Score", f'{data["education_score"]}%')

                st.write("✅ Matched Skills")
                st.write(data.get("matched_skills", []))

                st.write("⚠️ Missing Skills")
                st.write(data.get("missing_skills", []))
            else:
                st.error(f"Analyze failed ({res.status_code}): {res.text}")

        except RequestException as e:
            st.error(f"Cannot connect to backend. Is FastAPI running on {API_BASE}?")
            st.code(str(e))


# -------------------------
# 3) Suggestions
# -------------------------
st.subheader("3) Resume Improvement Suggestions")

if st.button("Get Suggestions", use_container_width=True):
    try:
        res = safe_get(f"{API_BASE}/suggestions/{cid}")

        if res.status_code == 200:
            data = res.json()
            suggestions = data.get("suggestions", [])
            if suggestions:
                for s in suggestions:
                    st.write(f"- {s}")
            else:
                st.info("No suggestions available yet. Try analyzing first.")
        else:
            st.error(f"Suggestions failed ({res.status_code}): {res.text}")

    except RequestException as e:
        st.error(f"Cannot connect to backend. Is FastAPI running on {API_BASE}?")
        st.code(str(e))


# -------------------------
# 4) Download PDF Report
# -------------------------
st.subheader("4) Download PDF Report")

if st.button("Generate & Download Report", use_container_width=True):
    try:
        res = safe_get(f"{API_BASE}/report/{cid}")

        if res.status_code == 200:
            st.download_button(
                label="⬇️ Download Report",
                data=res.content,
                file_name=f"candidate_{cid}_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            st.success("Report ready.")
        else:
            st.error(f"Report failed ({res.status_code}): {res.text}")

    except RequestException as e:
        st.error(f"Cannot connect to backend. Is FastAPI running on {API_BASE}?")
        st.code(str(e))