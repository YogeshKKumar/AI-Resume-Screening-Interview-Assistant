from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.embeddings import EmbeddingService
from app.models.entities import Embedding, Job, User
from app.repositories.jobs import JobRepository
from app.schemas.jobs import JobCreate, JobUpdate
from app.services.audit import audit


class JobService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = JobRepository(db)
        self.embeddings = EmbeddingService()

    async def create(self, payload: JobCreate, user: User) -> Job:
        job = Job(**payload.model_dump())
        await self.repo.add(job)
        await self.index(job)
        await audit(self.db, user, "job.create", "job", job.id)
        await self.db.commit()
        return job

    async def update(self, job: Job, payload: JobUpdate, user: User) -> Job:
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(job, key, value)
        await self.index(job)
        await audit(self.db, user, "job.update", "job", job.id)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def clone(self, job: Job, user: User) -> Job:
        data = {k: getattr(job, k) for k in ["title", "department", "required_skills", "preferred_skills", "minimum_experience", "maximum_experience", "location", "employment_type", "salary_range", "description", "responsibilities", "qualifications", "status"]}
        data["title"] = f"{data['title']} Copy"
        return await self.create(JobCreate(**data), user)

    async def index(self, job: Job) -> None:
        text = " ".join([job.title, job.department, job.description, " ".join(job.required_skills + job.preferred_skills)])
        self.db.add(Embedding(subject_type="job", subject_id=job.id, text=text, vector=self.embeddings.embed(text)))
