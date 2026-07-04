from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.security import decode_token
from app.core.config import get_settings
from app.database.session import get_db
from app.models.entities import User, UserRole

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_v1_prefix}/auth/login")

ROLE_PERMISSIONS = {
    UserRole.admin: {"manage_users", "manage_everything", "manage_candidates", "manage_jobs", "view_analytics", "generate_ai_reports", "view_candidates"},
    UserRole.hr: {"manage_candidates", "manage_jobs", "view_analytics", "generate_ai_reports", "view_candidates"},
    UserRole.recruiter: {"view_candidates", "generate_ai_reports"},
}


async def current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    try:
        user_id = decode_token(token, "access")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials") from exc
    user = await db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Inactive or missing user")
    return user


def require_permission(permission: str) -> Callable:
    async def dependency(user: User = Depends(current_user)) -> User:
        if permission not in ROLE_PERMISSIONS[user.role]:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user

    return dependency


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    return (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
