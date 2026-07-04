from fastapi import APIRouter

from app.api import admin, ai, analytics, auth, candidates, jobs, search

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(candidates.router)
api_router.include_router(jobs.router)
api_router.include_router(ai.router)
api_router.include_router(search.router)
api_router.include_router(analytics.router)
api_router.include_router(admin.router)
