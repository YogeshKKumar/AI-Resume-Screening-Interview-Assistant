from __future__ import annotations

import enum
import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


def uid() -> str:
    return str(uuid.uuid4())


class UserRole(str, enum.Enum):
    admin = "admin"
    hr = "hr"
    recruiter = "recruiter"


class CandidateStatus(str, enum.Enum):
    new = "new"
    shortlisted = "shortlisted"
    interviewing = "interviewing"
    hired = "hired"
    rejected = "rejected"


class JobStatus(str, enum.Enum):
    active = "active"
    archived = "archived"


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.recruiter)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    refresh_token_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    candidates: Mapped[list[Candidate]] = relationship(back_populates="owner")
    audit_logs: Mapped[list[AuditLog]] = relationship(back_populates="actor")


class Permission(Base):
    __tablename__ = "permissions"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    code: Mapped[str] = mapped_column(String(120), unique=True)
    description: Mapped[str] = mapped_column(String(255))


class Candidate(Base, TimestampMixin):
    __tablename__ = "candidates"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    owner_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    email: Mapped[str | None] = mapped_column(String(255), index=True)
    phone: Mapped[str | None] = mapped_column(String(80))
    linkedin: Mapped[str | None] = mapped_column(String(500))
    github: Mapped[str | None] = mapped_column(String(500))
    portfolio: Mapped[str | None] = mapped_column(String(500))
    total_experience: Mapped[float] = mapped_column(Float, default=0)
    current_company: Mapped[str | None] = mapped_column(String(255))
    previous_companies: Mapped[list[str]] = mapped_column(JSON, default=list)
    job_titles: Mapped[list[str]] = mapped_column(JSON, default=list)
    languages: Mapped[list[str]] = mapped_column(JSON, default=list)
    achievements: Mapped[list[str]] = mapped_column(JSON, default=list)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    status: Mapped[CandidateStatus] = mapped_column(Enum(CandidateStatus), default=CandidateStatus.new)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    owner: Mapped[User | None] = relationship(back_populates="candidates")
    skills: Mapped[list[CandidateSkill]] = relationship(back_populates="candidate", cascade="all, delete-orphan")
    experiences: Mapped[list[CandidateExperience]] = relationship(back_populates="candidate", cascade="all, delete-orphan")
    education: Mapped[list[CandidateEducation]] = relationship(back_populates="candidate", cascade="all, delete-orphan")
    uploads: Mapped[list[Upload]] = relationship(back_populates="candidate")
    analyses: Mapped[list[ResumeAnalysis]] = relationship(back_populates="candidate")
    notes: Mapped[list[CandidateNote]] = relationship(back_populates="candidate", cascade="all, delete-orphan")


class CandidateSkill(Base):
    __tablename__ = "candidate_skills"
    __table_args__ = (UniqueConstraint("candidate_id", "name", name="uq_candidate_skill"),)
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    name: Mapped[str] = mapped_column(String(120), index=True)
    years: Mapped[float | None] = mapped_column(Float)
    candidate: Mapped[Candidate] = relationship(back_populates="skills")


class CandidateExperience(Base):
    __tablename__ = "candidate_experience"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    title: Mapped[str] = mapped_column(String(255))
    company: Mapped[str] = mapped_column(String(255))
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    description: Mapped[str | None] = mapped_column(Text)
    candidate: Mapped[Candidate] = relationship(back_populates="experiences")


class CandidateEducation(Base):
    __tablename__ = "candidate_education"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    institution: Mapped[str] = mapped_column(String(255))
    degree: Mapped[str | None] = mapped_column(String(255))
    field: Mapped[str | None] = mapped_column(String(255))
    graduation_year: Mapped[int | None] = mapped_column(Integer)
    candidate: Mapped[Candidate] = relationship(back_populates="education")


class Job(Base, TimestampMixin):
    __tablename__ = "jobs"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    title: Mapped[str] = mapped_column(String(255), index=True)
    department: Mapped[str] = mapped_column(String(255), index=True)
    required_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    preferred_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    minimum_experience: Mapped[float] = mapped_column(Float, default=0)
    maximum_experience: Mapped[float | None] = mapped_column(Float)
    location: Mapped[str] = mapped_column(String(255))
    employment_type: Mapped[str] = mapped_column(String(120))
    salary_range: Mapped[str | None] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    responsibilities: Mapped[list[str]] = mapped_column(JSON, default=list)
    qualifications: Mapped[list[str]] = mapped_column(JSON, default=list)
    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.active)
    matches: Mapped[list[MatchResult]] = relationship(back_populates="job")


class Upload(Base, TimestampMixin):
    __tablename__ = "uploads"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str | None] = mapped_column(ForeignKey("candidates.id"), nullable=True)
    filename: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(120))
    storage_path: Mapped[str] = mapped_column(String(1000))
    size_bytes: Mapped[int] = mapped_column(Integer)
    candidate: Mapped[Candidate | None] = relationship(back_populates="uploads")


class ResumeAnalysis(Base, TimestampMixin):
    __tablename__ = "resume_analysis"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    version: Mapped[int] = mapped_column(Integer, default=1)
    raw_text: Mapped[str] = mapped_column(Text)
    parsed_json: Mapped[dict] = mapped_column(JSON)
    summary: Mapped[str] = mapped_column(Text)
    strengths: Mapped[list[str]] = mapped_column(JSON, default=list)
    weaknesses: Mapped[list[str]] = mapped_column(JSON, default=list)
    candidate: Mapped[Candidate] = relationship(back_populates="analyses")


class MatchResult(Base, TimestampMixin):
    __tablename__ = "match_results"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    job_id: Mapped[str] = mapped_column(ForeignKey("jobs.id"))
    score: Mapped[float] = mapped_column(Float)
    explanation: Mapped[str] = mapped_column(Text)
    missing_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    recommendation: Mapped[str] = mapped_column(Text)
    job: Mapped[Job] = relationship(back_populates="matches")


class InterviewQuestion(Base, TimestampMixin):
    __tablename__ = "interview_questions"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    job_id: Mapped[str | None] = mapped_column(ForeignKey("jobs.id"), nullable=True)
    difficulty: Mapped[str] = mapped_column(String(50))
    questions: Mapped[dict] = mapped_column(JSON)


class AISummary(Base, TimestampMixin):
    __tablename__ = "ai_summaries"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    subject_type: Mapped[str] = mapped_column(String(80))
    subject_id: Mapped[str] = mapped_column(String)
    version: Mapped[int] = mapped_column(Integer, default=1)
    content: Mapped[str] = mapped_column(Text)


class EvaluationHistory(Base, TimestampMixin):
    __tablename__ = "evaluation_history"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    kind: Mapped[str] = mapped_column(String(80))
    subject_id: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    actor_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(120))
    resource_type: Mapped[str] = mapped_column(String(120))
    resource_id: Mapped[str | None] = mapped_column(String)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    actor: Mapped[User | None] = relationship(back_populates="audit_logs")


class Embedding(Base, TimestampMixin):
    __tablename__ = "embeddings"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    subject_type: Mapped[str] = mapped_column(String(80))
    subject_id: Mapped[str] = mapped_column(String, index=True)
    vector: Mapped[list[float]] = mapped_column(JSON)
    text: Mapped[str] = mapped_column(Text)


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(255))
    body: Mapped[str] = mapped_column(Text)
    channel: Mapped[str] = mapped_column(String(50), default="in_app")
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)


class CandidateNote(Base, TimestampMixin):
    __tablename__ = "candidate_notes"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    author_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    body: Mapped[str] = mapped_column(Text)
    candidate: Mapped[Candidate] = relationship(back_populates="notes")
