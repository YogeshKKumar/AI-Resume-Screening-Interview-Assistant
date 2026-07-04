# Enterprise AI Resume Screening & Interview Assistant

HireMind AI is a production-oriented SaaS starter for HR teams and recruiters. It includes async FastAPI APIs, JWT/RBAC, normalized SQLAlchemy models, resume upload/parsing, configurable AI providers, semantic search, analytics dashboards, email/notification modules, Docker, NGINX, Alembic, CI, and a React 19 dashboard.

## Architecture

```mermaid
flowchart LR
  UI["React 19 + Vite SaaS UI"] --> API["FastAPI async REST API"]
  API --> DB["PostgreSQL / SQLAlchemy 2"]
  API --> Redis["Redis"]
  API --> Worker["Celery worker"]
  API --> AI["OpenAI / Gemini / Ollama / Mock"]
  API --> Storage["Local or S3-compatible storage"]
  API --> Search["Sentence Transformers + FAISS-style vector search"]
```

## Quick Start

```bash
cp .env.example backend/.env
docker compose up --build
```

Frontend: `http://localhost:8080`  
Backend docs: `http://localhost:8000/docs`

For local development, run the backend with `uvicorn app.main:app --reload` from `backend`, and run the frontend with `npm run dev` from `frontend`.

## Features

- Authentication: registration, login, refresh token, logout, forgot/reset password endpoints, JWT password hashing, protected routes.
- RBAC: admin, HR, recruiter permissions for user management, candidates, jobs, analytics, and AI reports.
- Candidates: PDF/DOCX/text upload, parsing, CRUD, notes, tags, pinning, search, pagination, sorting, soft delete.
- Resume intelligence: name, email, phone, links, skills, projects, languages, achievements, companies, job titles, experience.
- Jobs: CRUD, archive, clone, skills, experience range, department, location, salary, responsibilities, qualifications.
- AI workflows: resume analysis, summarization, matching, score explanation, missing skills, interview questions, assistant chat.
- Semantic search: deterministic fallback vectors plus Sentence Transformers support.
- Analytics: metric cards, trends, top skills, recent uploads, recruiter activity, experience distribution.
- Enterprise shell: audit logs, history, email templates, notifications, security headers, rate limiting, Docker, NGINX, CI.

## Database

```mermaid
erDiagram
  USERS ||--o{ CANDIDATES : owns
  CANDIDATES ||--o{ CANDIDATE_SKILLS : has
  CANDIDATES ||--o{ CANDIDATE_EXPERIENCE : has
  CANDIDATES ||--o{ CANDIDATE_EDUCATION : has
  CANDIDATES ||--o{ UPLOADS : stores
  CANDIDATES ||--o{ RESUME_ANALYSIS : analyzes
  JOBS ||--o{ MATCH_RESULTS : receives
  CANDIDATES ||--o{ MATCH_RESULTS : matches
  CANDIDATES ||--o{ INTERVIEW_QUESTIONS : generates
  USERS ||--o{ AUDIT_LOGS : acts
```

## AI Workflow

1. Recruiter uploads a resume.
2. Backend extracts text from PDF/DOCX/text and parses deterministic fields.
3. Configured AI provider generates summary, strengths, weaknesses, and recommendation.
4. Candidate skills and embeddings are indexed for search.
5. Recruiter matches candidates against a job and receives score, explanation, missing skills, and interview questions.

## API Documentation

Open Swagger at `/docs`. Main groups are `Authentication`, `Candidates`, `Jobs`, `AI`, `Semantic Search`, `Analytics`, and `Admin, History, Email, Notifications`.

## Deployment Notes

Set a strong `SECRET_KEY`, configure `DATABASE_URL`, and switch `AI_PROVIDER` to `openai`, `gemini`, or `ollama` when credentials/runtime are available. Use S3-compatible storage by setting `STORAGE_BACKEND=s3` and the S3 variables.

## Future Improvements

- Add organization multi-tenancy and billing.
- Replace mock email development flow with transactional provider webhooks.
- Add WebSocket notification streaming.
- Add object-level permission policies for large enterprise teams.
