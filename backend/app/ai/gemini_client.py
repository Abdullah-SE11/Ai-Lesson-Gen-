from __future__ import annotations

import httpx

from app.ai.client_base import AIClient
from app.ai.parsing import split_sections
from app.ai.prompts import LESSON_SYSTEM_PROMPT, build_user_prompt
from app.ai.types import GenerateInput, GenerateOutput
from app.settings import settings


class GeminiClient(AIClient):
    async def generate(self, inp: GenerateInput) -> GenerateOutput:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")

        user_prompt = build_user_prompt(
            grade=inp.grade,
            topic=inp.topic,
            standards=inp.standards,
            tone=inp.tone,
        )

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.gemini_model}:generateContent"
        )
        params = {"key": settings.gemini_api_key}
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": f"{LESSON_SYSTEM_PROMPT}\n\n{user_prompt}"},
                    ],
                }
            ]
        }

        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            r = await client.post(url, params=params, json=payload)
            r.raise_for_status()
            data = r.json()

        # Extract concatenated text parts
        candidates = data.get("candidates") or []
        parts = (
            (((candidates[0] or {}).get("content") or {}).get("parts")) if candidates else []
        ) or []
        text = "\n".join([(p.get("text") or "") for p in parts]).strip()
        sections = split_sections(text)

        return GenerateOutput(
            lesson_plan_markdown=sections.get("lessonplan", ""),
            worksheet_markdown=sections.get("worksheet", ""),
            answer_key_markdown=sections.get("answerkey", ""),
            raw_markdown=sections["raw"],
            provider="gemini",
            model=settings.gemini_model,
        )

