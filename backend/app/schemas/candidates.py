from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.entities import CandidateStatus


class SkillOut(BaseModel):
    id: str
    name: str
    years: float | None = None
    model_config = {"from_attributes": True}


class ExperienceOut(BaseModel):
    id: str
    title: str
    company: str
    description: str | None = None
    model_config = {"from_attributes": True}


class EducationOut(BaseModel):
    id: str
    institution: str
    degree: str | None = None
    field: str | None = None
    graduation_year: int | None = None
    model_config = {"from_attributes": True}


class CandidateBase(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    email: EmailStr | None = None
    phone: str | None = None
    linkedin: str | None = None
    github: str | None = None
    portfolio: str | None = None
    total_experience: float = 0
    current_company: str | None = None
    previous_companies: list[str] = []
    job_titles: list[str] = []
    languages: list[str] = []
    achievements: list[str] = []
    tags: list[str] = []
    status: CandidateStatus = CandidateStatus.new
    is_pinned: bool = False


class CandidateCreate(CandidateBase):
    skills: list[str] = []


class CandidateUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    status: CandidateStatus | None = None
    tags: list[str] | None = None
    is_pinned: bool | None = None


class CandidateOut(CandidateBase):
    id: str
    created_at: datetime
    updated_at: datetime
    skills: list[SkillOut] = []
    experiences: list[ExperienceOut] = []
    education: list[EducationOut] = []
    model_config = {"from_attributes": True}


class NoteCreate(BaseModel):
    body: str = Field(min_length=1)


class NoteOut(BaseModel):
    id: str
    body: str
    created_at: datetime
    model_config = {"from_attributes": True}
