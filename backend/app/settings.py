from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "ai-lesson-planner"
    environment: str = Field(default="dev", description="dev|staging|prod")
    api_prefix: str = "/api"

    # CORS
    cors_origins: str = Field(
        default="http://localhost:5173,http://localhost:3000,http://localhost:8080",
        description="Comma-separated list of allowed origins.",
    )

    # Database
    database_url: str = Field(
        default="sqlite:///./dev.db",
        description="SQLAlchemy/SQLModel database URL; use Postgres in prod.",
    )

    # Firebase
    firebase_project_id: str | None = None
    firebase_service_account_json: str | None = Field(
        default=None,
        description="Raw JSON string for Firebase service account (recommended via Secret Manager).",
    )
    disable_auth: bool = Field(
        default=False,
        description="Local dev only: when true, bypass Firebase auth and use X-Debug-Uid header.",
    )

    # AI providers
    ai_provider: str = Field(default="openai", description="openai|gemini")
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    openai_model: str = Field(default="gpt-4o-mini", description="OpenAI model name")
    gemini_model: str = Field(default="gemini-1.5-flash", description="Gemini model name")

    # Stripe
    stripe_secret_key: str | None = None
    stripe_webhook_secret: str | None = None
    stripe_price_id: str | None = None
    frontend_base_url: str = Field(default="http://localhost:8080", description="Flutter web base URL")


settings = Settings()

