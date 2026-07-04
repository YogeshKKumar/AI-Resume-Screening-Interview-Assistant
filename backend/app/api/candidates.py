from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_candidate_or_404
from app.database.session import get_db
from app.models.entities import Candidate, CandidateSkill, Upload, User
from app.permissions.rbac import current_user, require_permission
from app.repositories.candidates import CandidateRepository
from app.schemas.candidates import CandidateCreate, CandidateOut, CandidateUpdate, NoteCreate, NoteOut
from app.schemas.common import Message, Page
from app.services.ai_workflows import AIWorkflowService
from app.services.candidates import CandidateService
from app.services.resume_parser import extract_text, parse_resume_text
from app.services.storage import StorageService

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.get("", response_model=Page[CandidateOut])
async def list_candidates(q: str | None = None, page: int = 1, size: int = 20, sort: str = "-created_at", db: AsyncSession = Depends(get_db), _: User = Depends(require_permission("view_candidates"))):
    items, total = await CandidateRepository(db).search(q, page, size, sort)
    return Page(items=items, total=total, page=page, size=size)


@router.post("", response_model=CandidateOut)
async def create_candidate(payload: CandidateCreate, db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_candidates"))):
    return await CandidateService(db).create(payload, user)


@router.post("/upload", response_model=CandidateOut)
async def upload_resume(file: UploadFile = File(...), db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_candidates"))):
    path, size = await StorageService().save(file)
    text = extract_text(path)
    parsed = parse_resume_text(text)
    candidate = Candidate(
        owner_id=user.id,
        name=parsed["name"],
        email=parsed["email"],
        phone=parsed["phone"],
        linkedin=parsed["linkedin"],
        github=parsed["github"],
        portfolio=parsed["portfolio"],
        total_experience=parsed["total_experience"],
        current_company=parsed["current_company"],
        previous_companies=parsed["previous_companies"],
        job_titles=parsed["job_titles"],
        languages=parsed["languages"],
        achievements=parsed["achievements"],
    )
    candidate.skills = [CandidateSkill(name=skill) for skill in parsed["skills"]]
    db.add(candidate)
    await db.flush()
    db.add(Upload(candidate_id=candidate.id, filename=file.filename or "resume", content_type=file.content_type or "application/octet-stream", storage_path=path, size_bytes=size))
    await AIWorkflowService(db).analyze_resume(candidate, text, parsed, user)
    await CandidateService(db).index(candidate)
    await db.commit()
    return (
        await db.execute(
            select(Candidate)
            .options(selectinload(Candidate.skills), selectinload(Candidate.experiences), selectinload(Candidate.education))
            .where(Candidate.id == candidate.id)
        )
    ).scalar_one()


@router.get("/{candidate_id}", response_model=CandidateOut)
async def get_candidate(candidate: Candidate = Depends(get_candidate_or_404), _: User = Depends(require_permission("view_candidates"))):
    return candidate


@router.patch("/{candidate_id}", response_model=CandidateOut)
async def update_candidate(payload: CandidateUpdate, candidate: Candidate = Depends(get_candidate_or_404), db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_candidates"))):
    return await CandidateService(db).update(candidate, payload, user)


@router.delete("/{candidate_id}", response_model=Message)
async def delete_candidate(candidate: Candidate = Depends(get_candidate_or_404), db: AsyncSession = Depends(get_db), user: User = Depends(require_permission("manage_candidates"))):
    await CandidateService(db).soft_delete(candidate, user)
    return Message(message="Candidate deleted")


@router.post("/{candidate_id}/notes", response_model=NoteOut)
async def add_note(payload: NoteCreate, candidate: Candidate = Depends(get_candidate_or_404), db: AsyncSession = Depends(get_db), user: User = Depends(current_user)):
    return await CandidateService(db).note(candidate, payload, user)
