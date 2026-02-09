from __future__ import annotations

import logging
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.ai.factory import get_ai_client
from app.ai.types import GenerateInput
from app.auth.deps import get_current_user
from app.auth.models import AuthedUser
from app.db import get_session
from app.models import GeneratedArtifact, User, now_utc

log = logging.getLogger(__name__)

router = APIRouter()


class GenerateLessonRequest(BaseModel):
    grade: str = Field(min_length=1, max_length=40)
    topic: str = Field(min_length=2, max_length=200)
    user_id: str = Field(min_length=1, max_length=128)


class GenerateLessonMeta(BaseModel):
    provider: str
    model: str
    is_pro: bool
    quota_used: int
    quota_limit: int


class GenerateLessonResponse(BaseModel):
    # Structured JSON (fielded), content is markdown strings produced by providers
    lesson_plan: str
    worksheet: str
    answer_key: str
    meta: GenerateLessonMeta


def _ensure_period(user: User) -> None:
    now = now_utc()
    if user.period_end <= now:
        user.period_start = now
        user.period_end = now + timedelta(days=30)
        user.used_this_period = 0


@router.post("/generate-lesson", response_model=GenerateLessonResponse)
async def generate_lesson(
    req: GenerateLessonRequest,
    authed: AuthedUser = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> GenerateLessonResponse:
    # Firebase-authenticated: user_id must match token uid
    if req.user_id != authed.uid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="user_id does not match authenticated user")

    user = session.get(User, authed.uid)
    if user is None:
        user = User(uid=authed.uid, email=authed.email)
        session.add(user)
        session.commit()
        session.refresh(user)

    # Stripe subscription status: source of truth is our DB field synced by webhooks
    # (user.is_pro, stripe_customer_id/subscription_id updated in /stripe/webhook)
    _ensure_period(user)
    if (not user.is_pro) and (user.used_this_period >= user.monthly_quota):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Free tier limit reached. Upgrade to Pro for unlimited generations.",
        )

    client = get_ai_client()
    try:
        out = await client.generate(GenerateInput(grade=req.grade, topic=req.topic))
    except Exception as e:
        log.exception("AI generation failed")
        raise HTTPException(status_code=502, detail="AI generation failed") from e

    artifact = GeneratedArtifact(
        uid=user.uid,
        grade=req.grade,
        topic=req.topic,
        standards=None,
        tone=None,
        provider=out.provider,
        model=out.model,
        lesson_plan_markdown=out.lesson_plan_markdown,
        worksheet_markdown=out.worksheet_markdown,
        answer_key_markdown=out.answer_key_markdown,
        raw_markdown=out.raw_markdown,
    )
    session.add(artifact)

    user.used_this_period += 1
    session.add(user)
    session.commit()

    return GenerateLessonResponse(
        lesson_plan=out.lesson_plan_markdown,
        worksheet=out.worksheet_markdown,
        answer_key=out.answer_key_markdown,
        meta=GenerateLessonMeta(
            provider=out.provider,
            model=out.model,
            is_pro=user.is_pro,
            quota_used=user.used_this_period,
            quota_limit=user.monthly_quota,
        ),
    )

