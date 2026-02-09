from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.logging import configure_logging
from app.db import create_db_and_tables
from app.middleware.firebase_auth import FirebaseAuthMiddleware
from app.settings import settings


def create_app() -> FastAPI:
    configure_logging()

    app = FastAPI(title=settings.app_name)

    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(
        FirebaseAuthMiddleware,
        public_paths={
            f"{settings.api_prefix}/health",
        },
        public_prefixes=(
            f"{settings.api_prefix}/stripe/",
        ),
    )

    @app.on_event("startup")
    def _startup() -> None:
        create_db_and_tables()

    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()

