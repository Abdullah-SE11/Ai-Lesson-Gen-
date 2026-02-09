from __future__ import annotations

from fastapi import APIRouter

from app.api.routes.generate import router as generate_router
from app.api.routes.generate_lesson import router as generate_lesson_router
from app.api.routes.health import router as health_router
from app.api.routes.history import router as history_router
from app.api.routes.billing import router as billing_router
from app.api.routes.stripe_webhook import router as stripe_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(generate_router, tags=["generate"])
api_router.include_router(generate_lesson_router, tags=["generate"])
api_router.include_router(history_router, tags=["history"])
api_router.include_router(billing_router, tags=["billing"])
api_router.include_router(stripe_router, tags=["stripe"])

