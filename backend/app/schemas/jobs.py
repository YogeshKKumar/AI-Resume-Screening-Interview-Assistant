from datetime import datetime

from pydantic import BaseModel, Field

from app.models.entities import JobStatus


class JobBase(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    department: str
    required_skills: list[str] = []
    preferred_skills: list[str] = []
    minimum_experience: float = 0
    maximum_experience: float | None = None
    location: str
    employment_type: str
    salary_range: str | None = None
    description: str
    responsibilities: list[str] = []
    qualifications: list[str] = []
    status: JobStatus = JobStatus.active


class JobCreate(JobBase):
    model_config = {"extra": "forbid"}


class JobUpdate(BaseModel):
    title: str | None = None
    department: str | None = None
    required_skills: list[str] | None = None
    preferred_skills: list[str] | None = None
    minimum_experience: float | None = None
    maximum_experience: float | None = None
    location: str | None = None
    employment_type: str | None = None
    salary_range: str | None = None
    description: str | None = None
    responsibilities: list[str] | None = None
    qualifications: list[str] | None = None
    status: JobStatus | None = None


class JobOut(JobBase):
    id: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
