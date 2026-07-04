import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader

COMMON_SKILLS = {
    "python",
    "fastapi",
    "django",
    "react",
    "typescript",
    "sql",
    "postgresql",
    "redis",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "machine learning",
    "nlp",
    "tensorflow",
    "pytorch",
    "celery",
    "graphql",
    "node",
    "java",
    "go",
}


def extract_text(path: str) -> str:
    file_path = Path(path)
    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if file_path.suffix.lower() == ".docx":
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    return file_path.read_text(encoding="utf-8", errors="ignore")


def parse_resume_text(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    email = next(iter(re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", text)), None)
    phone = next(iter(re.findall(r"(?:\+?\d[\d\s().-]{8,}\d)", text)), None)
    urls = re.findall(r"https?://[^\s)]+", text)
    lowered = text.lower()
    skills = sorted({skill for skill in COMMON_SKILLS if skill in lowered})
    experience_match = re.search(r"(\d+(?:\.\d+)?)\+?\s+years?", lowered)
    total_experience = float(experience_match.group(1)) if experience_match else 0.0
    name = lines[0][:120] if lines else (email.split("@")[0] if email else "Unknown Candidate")
    job_titles = [line for line in lines if any(word in line.lower() for word in ["engineer", "developer", "manager", "analyst", "architect"])][:5]
    companies = re.findall(r"(?:at|@)\s+([A-Z][A-Za-z0-9& .-]{2,})", text)
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "linkedin": next((u for u in urls if "linkedin" in u), None),
        "github": next((u for u in urls if "github" in u), None),
        "portfolio": next((u for u in urls if "linkedin" not in u and "github" not in u), None),
        "skills": skills,
        "experience": [],
        "education": [],
        "certifications": [line for line in lines if "certified" in line.lower() or "certification" in line.lower()],
        "projects": [line for line in lines if "project" in line.lower()][:8],
        "languages": [language for language in ["English", "Hindi", "Spanish", "French", "German"] if language.lower() in lowered],
        "achievements": [line for line in lines if any(w in line.lower() for w in ["award", "achieved", "improved", "increased", "reduced"])][:8],
        "total_experience": total_experience,
        "current_company": companies[0] if companies else None,
        "previous_companies": companies[1:],
        "job_titles": job_titles,
    }
