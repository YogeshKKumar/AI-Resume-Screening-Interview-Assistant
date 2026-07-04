from pydantic import BaseModel


class MetricCard(BaseModel):
    label: str
    value: float | int | str
    delta: float = 0


class AnalyticsDashboard(BaseModel):
    cards: list[MetricCard]
    top_skills: list[dict]
    hiring_trends: list[dict]
    recent_uploads: list[dict]
    active_recruiters: list[dict]
    experience_distribution: list[dict]
