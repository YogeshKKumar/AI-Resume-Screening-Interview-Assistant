from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_job_or_404
from app.database.session import get_db
from app.models.entities import Job, JobStatus, User
from app.permissions.rbac import require_permission
from app.repositories.jobs import JobRepository
from app.schemas.common import Message, Page
from app.schemas.jobs import JobCreate, JobOut, JobUpdate
from app.services.jobs import JobService

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("", response_model=Page[JobOut])
async def list_jobs(q: str | None = None, page: int = 1, size: int = 20, db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("view_candidates"))):
    items, total = await JobRepository(db).search(q, page, size)
    return Page(items=items, total=total, page=page, size=size)


@router.post("", response_model=JobOut)
async def create_job(payload: JobCreate, db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_jobs"))):
    return await JobService(db).create(payload, user)


@router.get("/{job_id}", response_model=JobOut)
async def get_job(job: Job = Depends(get_job_or_404), _: User = Depends(require_permission("view_candidates"))):
    return job


@router.patch("/{job_id}", response_model=JobOut)
async def update_job(payload: JobUpdate, job: Job = Depends(get_job_or_404), db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_jobs"))):
    return await JobService(db).update(job, payload, user)


@router.delete("/{job_id}", response_model=Message)
async def archive_job(job: Job = Depends(get_job_or_404), db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_jobs"))):
    job.status = JobStatus.archived
    await db.commit()
    return Message(message="Job archived")


@router.post("/{job_id}/clone", response_model=JobOut)
async def clone_job(job: Job = Depends(get_job_or_404), db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_jobs"))):
    return await JobService(db).clone(job, user)
