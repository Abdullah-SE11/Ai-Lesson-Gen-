from __future__ import annotations

from pydantic import BaseModel


class GenerateInput(BaseModel):
    grade: str
    topic: str
    standards: str | None = None
    tone: str | None = None


class GenerateOutput(BaseModel):
    lesson_plan_markdown: str
    worksheet_markdown: str
    answer_key_markdown: str
    raw_markdown: str
    provider: str
    model: str

