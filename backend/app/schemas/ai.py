from datetime import datetime

from pydantic import BaseModel


class ResumeParseResult(BaseModel):
    candidate_id: str
    summary: str
    skills: list[str]
    strengths: list[str]
    weaknesses: list[str]


class MatchRequest(BaseModel):
    candidate_id: str
    job_id: str


class MatchOut(BaseModel):
    id: str
    candidate_id: str
    job_id: str
    score: float
    explanation: str
    missing_skills: list[str]
    recommendation: str
    created_at: datetime
    model_config = {"from_attributes": True}


class InterviewRequest(BaseModel):
    candidate_id: str
    job_id: str | None = None
    difficulty: str = "medium"


class InterviewOut(BaseModel):
    id: str
    candidate_id: str
    job_id: str | None
    difficulty: str
    questions: dict
    created_at: datetime
    model_config = {"from_attributes": True}


class ChatRequest(BaseModel):
    message: str
    context: dict = {}


class ChatResponse(BaseModel):
    answer: str
