from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.entities import User
from app.permissions.rbac import require_permission
from app.services.search import SemanticSearchService

router = APIRouter(prefix="/search", tags=["Semantic Search"])


@router.get("/candidates")
async def search_candidates(q: str, limit: int = 20, db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("view_candidates"))):
    return await SemanticSearchService(db).candidates(q, limit)
