from __future__ import annotations

from app.ai.client_base import AIClient
from app.ai.gemini_client import GeminiClient
from app.ai.openai_client import OpenAIClient
from app.settings import settings


def get_ai_client() -> AIClient:
    provider = (settings.ai_provider or "openai").lower().strip()
    if provider == "gemini":
        return GeminiClient()
    return OpenAIClient()

