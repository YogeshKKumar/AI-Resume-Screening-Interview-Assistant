from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import Candidate, CandidateSkill, Job, MatchResult, Upload, User
from app.schemas.analytics import AnalyticsDashboard, MetricCard


class AnalyticsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def dashboard(self) -> AnalyticsDashboard:
        total_candidates = await self._count(Candidate)
        total_jobs = await self._count(Job)
        avg_match = (await self.db.execute(select(func.avg(MatchResult.score)))).scalar() or 0
        top_skills_rows = (await self.db.execute(select(CandidateSkill.name, func.count()).group_by(CandidateSkill.name).order_by(func.count().desc()).limit(10))).all()
        uploads = (await self.db.execute(select(Upload.filename, Upload.created_at).order_by(Upload.created_at.desc()).limit(8))).all()
        recruiters = (await self.db.execute(select(User.full_name, func.count(Candidate.id)).join(Candidate, Candidate.owner_id == User.id, isouter=True).group_by(User.full_name).limit(8))).all()
        trends = (await self.db.execute(select(func.date(Candidate.created_at), func.count()).group_by(func.date(Candidate.created_at)).order_by(func.date(Candidate.created_at)).limit(30))).all()
        exp = (await self.db.execute(select(Candidate.total_experience, func.count()).group_by(Candidate.total_experience).limit(12))).all()
        return AnalyticsDashboard(
            cards=[
                MetricCard(label="Total Candidates", value=total_candidates),
                MetricCard(label="Total Jobs", value=total_jobs),
                MetricCard(label="Average Match Score", value=round(float(avg_match), 1)),
                MetricCard(label="Active Recruiters", value=len(recruiters)),
            ],
            top_skills=[{"name": name, "value": count} for name, count in top_skills_rows],
            hiring_trends=[{"date": str(day), "candidates": count} for day, count in trends],
            recent_uploads=[{"filename": filename, "created_at": created_at.isoformat()} for filename, created_at in uploads],
            active_recruiters=[{"name": name, "value": count} for name, count in recruiters],
            experience_distribution=[{"years": years, "value": count} for years, count in exp],
        )

    async def _count(self, model: type) -> int:
        return int((await self.db.execute(select(func.count()).select_from(model))).scalar_one())
