from __future__ import annotations

import logging
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.ai.factory import get_ai_client
from app.ai.types import GenerateInput, GenerateOutput
from app.auth.deps import get_current_user
from app.auth.models import AuthedUser
from app.db import get_session
from app.models import GeneratedArtifact, User, now_utc

log = logging.getLogger(__name__)

router = APIRouter()


def _ensure_period(user: User) -> None:
    now = now_utc()
    if user.period_end <= now:
        user.period_start = now
        user.period_end = now + timedelta(days=30)
        user.used_this_period = 0


@router.post("/generate", response_model=GenerateOutput)
async def generate(
    inp: GenerateInput,
    authed: AuthedUser = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> GenerateOutput:
    user = session.get(User, authed.uid)
    if user is None:
        user = User(uid=authed.uid, email=authed.email)
        session.add(user)
        session.commit()
        session.refresh(user)

    _ensure_period(user)
    if user.used_this_period >= user.monthly_quota and not user.is_pro:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Quota exceeded. Please upgrade to Pro.",
        )

    client = get_ai_client()
    try:
        out = await client.generate(inp)
    except Exception as e:
        log.exception("AI generation failed")
        raise HTTPException(status_code=502, detail="AI generation failed") from e

    artifact = GeneratedArtifact(
        uid=user.uid,
        grade=inp.grade,
        topic=inp.topic,
        standards=inp.standards,
        tone=inp.tone,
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

    return out

