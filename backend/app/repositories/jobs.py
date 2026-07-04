from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import Job
from app.repositories.base import Repository


class JobRepository(Repository[Job]):
    def __init__(self, db: AsyncSession):
        super().__init__(Job, db)

    async def search(self, query: str | None, page: int, size: int) -> tuple[list[Job], int]:
        stmt = select(Job)
        if query:
            like = f"%{query}%"
            stmt = stmt.where(Job.title.ilike(like) | Job.department.ilike(like) | Job.location.ilike(like))
        stmt = stmt.order_by(Job.created_at.desc())
        return await self.page(stmt, page, size)
