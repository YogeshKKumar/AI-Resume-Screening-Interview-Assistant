from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.embeddings import EmbeddingService
from app.models.entities import Candidate, Embedding


class SemanticSearchService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.embeddings = EmbeddingService()

    async def candidates(self, query: str, limit: int = 20) -> list[dict]:
        q = self.embeddings.embed(query)
        rows = (await self.db.execute(select(Embedding).where(Embedding.subject_type == "candidate"))).scalars().all()
        scored = sorted(((self.embeddings.cosine(q, row.vector), row) for row in rows), key=lambda item: item[0], reverse=True)[:limit]
        results = []
        for score, row in scored:
            candidate = await self.db.get(Candidate, row.subject_id)
            if candidate and not candidate.is_deleted:
                results.append({"id": candidate.id, "name": candidate.name, "score": round(score * 100, 2), "snippet": row.text[:220]})
        return results
