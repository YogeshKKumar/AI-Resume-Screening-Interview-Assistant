from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import AuditLog, User


async def audit(db: AsyncSession, actor: User | None, action: str, resource_type: str, resource_id: str | None, metadata: dict | None = None) -> None:
    db.add(AuditLog(actor_id=actor.id if actor else None, action=action, resource_type=resource_type, resource_id=resource_id, metadata_json=metadata or {}))
