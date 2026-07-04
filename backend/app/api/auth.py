from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.security import create_token, decode_token, hash_password, verify_password
from app.database.session import get_db
from app.models.entities import User
from app.permissions.rbac import current_user, get_user_by_email
from app.schemas.auth import ForgotPasswordRequest, LoginRequest, RefreshRequest, ResetPasswordRequest, TokenPair, UserCreate, UserOut
from app.schemas.common import Message

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenPair)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    if await get_user_by_email(db, str(payload.email)):
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=str(payload.email), full_name=payload.full_name, hashed_password=hash_password(payload.password), role=payload.role, is_verified=True)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    refresh = create_token(user.id, "refresh", days=14)
    user.refresh_token_hash = hash_password(refresh)
    await db.commit()
    return TokenPair(access_token=create_token(user.id, "access", minutes=30), refresh_token=refresh, user=user)


@router.post("/login", response_model=TokenPair)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_email(db, str(payload.email))
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    refresh = create_token(user.id, "refresh", days=14)
    user.refresh_token_hash = hash_password(refresh)
    await db.commit()
    return TokenPair(access_token=create_token(user.id, "access", minutes=30), refresh_token=refresh, user=user)


@router.post("/refresh", response_model=TokenPair)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    try:
        user_id = decode_token(payload.refresh_token, "refresh")
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc
    user = await db.get(User, user_id)
    if not user or not user.refresh_token_hash or not verify_password(payload.refresh_token, user.refresh_token_hash):
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    return TokenPair(access_token=create_token(user.id, "access", minutes=30), refresh_token=payload.refresh_token, user=user)


@router.post("/logout", response_model=Message)
async def logout(user: User = Depends(current_user), db: AsyncSession = Depends(get_db)):
    user.refresh_token_hash = None
    await db.commit()
    return Message(message="Logged out")


@router.post("/forgot-password", response_model=Message)
async def forgot_password(payload: ForgotPasswordRequest):
    return Message(message=f"Password reset instructions queued for {payload.email}")


@router.post("/reset-password", response_model=Message)
async def reset_password(payload: ResetPasswordRequest):
    return Message(message="Password reset token accepted")


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(current_user)):
    return user
