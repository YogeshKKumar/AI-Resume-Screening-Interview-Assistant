from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_job_or_404
from app.database.session import get_db
from app.models.entities import Job, User
from app.permissions.rbac import require_permission
from app.schemas.ai import ChatRequest, ChatResponse, InterviewOut, InterviewRequest, MatchOut, MatchRequest
from app.services.ai_workflows import AIWorkflowService, load_candidate

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/match", response_model=MatchOut)
async def match(payload: MatchRequest, db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("generate_ai_reports"))):
    candidate = await load_candidate(db, payload.candidate_id)
    job = await get_job_or_404(payload.job_id, db)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return await AIWorkflowService(db).match(candidate, job, user)


@router.post("/interview-questions", response_model=InterviewOut)
async def questions(payload: InterviewRequest, db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("generate_ai_reports"))):
    candidate = await load_candidate(db, payload.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    job = await db.get(Job, payload.job_id) if payload.job_id else None
    return await AIWorkflowService(db).interview_questions(candidate, job, payload.difficulty, user)


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("generate_ai_reports"))):
    return ChatResponse(answer=await AIWorkflowService(db).chat(payload.message, payload.context))
