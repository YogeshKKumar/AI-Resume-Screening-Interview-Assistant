from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.service import AnalyticsService
from app.database.session import get_db
from app.models.entities import User
from app.permissions.rbac import require_permission
from app.schemas.analytics import AnalyticsDashboard

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=AnalyticsDashboard)
async def dashboard(db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("view_analytics"))):
    return await AnalyticsService(db).dashboard()
