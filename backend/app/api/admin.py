from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.entities import AuditLog, EvaluationHistory, Notification, User
from app.permissions.rbac import current_user, require_permission
from app.schemas.auth import UserOut
from app.schemas.common import Message
from app.services.email import EmailService

router = APIRouter(tags=["Admin, History, Email, Notifications"])


@router.get("/users", response_model=list[UserOut])
async def users(db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("manage_users"))):
    return (await db.execute(select(User).order_by(User.created_at.desc()))).scalars().all()


@router.get("/history")
async def history(db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("generate_ai_reports"))):
    rows = (await db.execute(select(EvaluationHistory).order_by(EvaluationHistory.created_at.desc()).limit(100))).scalars().all()
    return rows


@router.get("/audit-logs")
async def audit_logs(db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("manage_everything"))):
    return (await db.execute(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(200))).scalars().all()


@router.get("/notifications")
async def notifications(db: AsyncSession = Depends(get_db), user: User = Depends(current_user)):
    return (await db.execute(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc()))).scalars().all()


@router.post("/emails/interview-invitation", response_model=Message)
async def email_invitation(to: str, name: str, db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("manage_candidates"))):
    EmailService().send(to, "Interview invitation", "Interview Invitation", name, "Your interview invitation is ready.")
    return Message(message="Email sent")
