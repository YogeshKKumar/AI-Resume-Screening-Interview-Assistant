from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.session import get_db
from app.models.entities import Candidate, Job


async def get_candidate_or_404(candidate_id: str, db: AsyncSession = Depends(get_db)) -> Candidate:
    candidate = (
        await db.execute(
            select(Candidate)
            .options(selectinload(Candidate.skills), selectinload(Candidate.experiences), selectinload(Candidate.education))
            .where(Candidate.id == candidate_id)
        )
    ).scalar_one_or_none()
    if not candidate or candidate.is_deleted:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


async def get_job_or_404(job_id: str, db: AsyncSession = Depends(get_db)) -> Job:
    job = await db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
