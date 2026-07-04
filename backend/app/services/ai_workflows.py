import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.providers import get_ai_provider
from app.models.entities import Candidate, CandidateSkill, InterviewQuestion, Job, MatchResult, ResumeAnalysis, User
from app.services.audit import audit


class AIWorkflowService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.provider = get_ai_provider()

    async def analyze_resume(self, candidate: Candidate, raw_text: str, parsed: dict, user: User) -> ResumeAnalysis:
        prompt = f"Return compact JSON with summary,strengths,weaknesses for this parsed resume:\n{json.dumps(parsed)[:8000]}"
        response = await self.provider.complete("You are an enterprise HR resume analysis assistant. Return JSON only.", prompt)
        try:
            ai_json = json.loads(response)
        except json.JSONDecodeError:
            ai_json = {"summary": response[:1200], "strengths": [], "weaknesses": []}
        for skill in parsed.get("skills", []):
            if skill not in [s.name for s in candidate.skills]:
                candidate.skills.append(CandidateSkill(name=skill))
        analysis = ResumeAnalysis(
            candidate_id=candidate.id,
            raw_text=raw_text,
            parsed_json=parsed,
            summary=ai_json.get("summary", ""),
            strengths=ai_json.get("strengths", []),
            weaknesses=ai_json.get("weaknesses", []),
        )
        self.db.add(analysis)
        await audit(self.db, user, "ai.resume_analysis", "candidate", candidate.id)
        await self.db.commit()
        await self.db.refresh(analysis)
        return analysis

    async def match(self, candidate: Candidate, job: Job, user: User) -> MatchResult:
        candidate_skills = {skill.name.lower() for skill in candidate.skills}
        required = {skill.lower() for skill in job.required_skills}
        preferred = {skill.lower() for skill in job.preferred_skills}
        covered = len(candidate_skills & required)
        missing = sorted(required - candidate_skills)
        skill_score = covered / max(len(required), 1)
        exp_score = 1.0 if candidate.total_experience >= job.minimum_experience else candidate.total_experience / max(job.minimum_experience, 1)
        pref_score = len(candidate_skills & preferred) / max(len(preferred), 1) if preferred else 1.0
        score = round((skill_score * 0.6 + exp_score * 0.25 + pref_score * 0.15) * 100, 2)
        recommendation = "Strong match" if score >= 80 else "Interview for validation" if score >= 60 else "Consider only if pipeline is thin"
        explanation = f"{candidate.name} covers {covered}/{len(required)} required skills and has {candidate.total_experience} years against a {job.minimum_experience} year minimum."
        result = MatchResult(candidate_id=candidate.id, job_id=job.id, score=score, explanation=explanation, missing_skills=missing, recommendation=recommendation)
        self.db.add(result)
        await audit(self.db, user, "ai.match", "job", job.id, {"candidate_id": candidate.id, "score": score})
        await self.db.commit()
        await self.db.refresh(result)
        return result

    async def interview_questions(self, candidate: Candidate, job: Job | None, difficulty: str, user: User) -> InterviewQuestion:
        skills = ", ".join(skill.name for skill in candidate.skills) or "general software delivery"
        title = job.title if job else "the target role"
        questions = {
            "technical": [f"Explain a {difficulty} {skill} problem you solved in production." for skill in list(skills.split(', '))[:4]],
            "behavioral": ["Describe a time you handled conflicting stakeholder priorities.", "Tell me about a project that did not go as planned."],
            "scenario": [f"How would you evaluate a legacy system before joining {title}?"],
            "coding": [f"Design and implement a small service relevant to {title} with tests."],
            "follow_up": ["What trade-offs did you consider?", "How did you measure success?"],
        }
        record = InterviewQuestion(candidate_id=candidate.id, job_id=job.id if job else None, difficulty=difficulty, questions=questions)
        self.db.add(record)
        await audit(self.db, user, "ai.interview_questions", "candidate", candidate.id)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def chat(self, message: str, context: dict) -> str:
        return await self.provider.complete("You are an HR copilot. Be concise, actionable, and evidence-based.", f"Context: {json.dumps(context)}\nQuestion: {message}")


async def load_candidate(db: AsyncSession, candidate_id: str) -> Candidate | None:
    return (await db.execute(select(Candidate).options(selectinload(Candidate.skills)).where(Candidate.id == candidate_id))).scalar_one_or_none()
