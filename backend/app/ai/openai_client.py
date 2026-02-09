from __future__ import annotations

import httpx

from app.ai.client_base import AIClient
from app.ai.parsing import split_sections
from app.ai.prompts import LESSON_SYSTEM_PROMPT, build_user_prompt
from app.ai.types import GenerateInput, GenerateOutput
from app.settings import settings


class OpenAIClient(AIClient):
    async def generate(self, inp: GenerateInput) -> GenerateOutput:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set")

        user_prompt = build_user_prompt(
            grade=inp.grade,
            topic=inp.topic,
            standards=inp.standards,
            tone=inp.tone,
        )

        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        payload = {
            "model": settings.openai_model,
            "messages": [
                {"role": "system", "content": LESSON_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.4,
        }

        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            r = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()

        text = (data["choices"][0]["message"]["content"] or "").strip()
        sections = split_sections(text)

        return GenerateOutput(
            lesson_plan_markdown=sections.get("lessonplan", ""),
            worksheet_markdown=sections.get("worksheet", ""),
            answer_key_markdown=sections.get("answerkey", ""),
            raw_markdown=sections["raw"],
            provider="openai",
            model=settings.openai_model,
        )

