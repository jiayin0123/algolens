from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import analysis, deadlock, functions, health, runs, scheduling

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(runs.router)
api_router.include_router(analysis.router)
api_router.include_router(functions.router)
api_router.include_router(scheduling.router)
api_router.include_router(deadlock.router)
