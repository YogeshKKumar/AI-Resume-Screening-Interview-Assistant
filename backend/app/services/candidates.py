from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.embeddings import EmbeddingService
from app.models.entities import Candidate, CandidateNote, CandidateSkill, Embedding, User
from app.repositories.candidates import CandidateRepository
from app.schemas.candidates import CandidateCreate, CandidateUpdate, NoteCreate
from app.services.audit import audit


class CandidateService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = CandidateRepository(db)
        self.embeddings = EmbeddingService()

    async def create(self, payload: CandidateCreate, user: User) -> Candidate:
        candidate = Candidate(owner_id=user.id, **payload.model_dump(exclude={"skills"}))
        candidate.skills = [CandidateSkill(name=skill.strip()) for skill in payload.skills if skill.strip()]
        await self.repo.add(candidate)
        await self.index(candidate)
        await audit(self.db, user, "candidate.create", "candidate", candidate.id)
        await self.db.commit()
        return candidate

    async def update(self, candidate: Candidate, payload: CandidateUpdate, user: User) -> Candidate:
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(candidate, key, value)
        await self.index(candidate)
        await audit(self.db, user, "candidate.update", "candidate", candidate.id)
        await self.db.commit()
        return candidate

    async def soft_delete(self, candidate: Candidate, user: User) -> None:
        candidate.is_deleted = True
        await audit(self.db, user, "candidate.delete", "candidate", candidate.id)
        await self.db.commit()

    async def note(self, candidate: Candidate, payload: NoteCreate, user: User) -> CandidateNote:
        note = CandidateNote(candidate_id=candidate.id, author_id=user.id, body=payload.body)
        self.db.add(note)
        await audit(self.db, user, "candidate.note", "candidate", candidate.id)
        await self.db.commit()
        await self.db.refresh(note)
        return note

    async def index(self, candidate: Candidate) -> None:
        text = " ".join([candidate.name, candidate.current_company or "", " ".join(candidate.job_titles), " ".join(s.name for s in candidate.skills)])
        self.db.add(Embedding(subject_type="candidate", subject_id=candidate.id, text=text, vector=self.embeddings.embed(text)))
