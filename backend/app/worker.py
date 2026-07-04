from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("resume_ai", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="resume_ai.ping")
def ping() -> str:
    return "pong"
