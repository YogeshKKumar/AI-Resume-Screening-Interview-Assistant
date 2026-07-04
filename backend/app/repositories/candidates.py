from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.entities import Candidate
from app.repositories.base import Repository


class CandidateRepository(Repository[Candidate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Candidate, db)

    async def search(self, query: str | None, page: int, size: int, sort: str = "created_at") -> tuple[list[Candidate], int]:
        stmt = select(Candidate).options(selectinload(Candidate.skills), selectinload(Candidate.experiences), selectinload(Candidate.education)).where(Candidate.is_deleted.is_(False))
        if query:
            like = f"%{query}%"
            stmt = stmt.where(or_(Candidate.name.ilike(like), Candidate.email.ilike(like), Candidate.current_company.ilike(like)))
        order_col = getattr(Candidate, sort.lstrip("-"), Candidate.created_at)
        stmt = stmt.order_by(order_col.desc() if sort.startswith("-") else order_col.asc())
        return await self.page(stmt, page, size)
