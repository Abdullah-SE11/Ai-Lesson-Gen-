from __future__ import annotations

from datetime import datetime, timezone
from datetime import timedelta
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def in_30_days() -> datetime:
    return now_utc() + timedelta(days=30)


class User(SQLModel, table=True):
    uid: str = Field(primary_key=True)
    email: Optional[str] = Field(default=None, index=True)

    created_at: datetime = Field(default_factory=now_utc)

    # Billing / entitlement
    is_pro: bool = Field(default=False, index=True)
    monthly_quota: int = Field(default=10, description="Allowed generations per period")
    used_this_period: int = Field(default=0)
    period_start: datetime = Field(default_factory=now_utc)
    period_end: datetime = Field(default_factory=in_30_days)

    stripe_customer_id: Optional[str] = Field(default=None, index=True)
    stripe_subscription_id: Optional[str] = Field(default=None, index=True)


class GeneratedArtifact(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    uid: str = Field(index=True, foreign_key="user.uid")
    created_at: datetime = Field(default_factory=now_utc, index=True)

    grade: str
    topic: str
    standards: Optional[str] = None
    tone: Optional[str] = None

    provider: str
    model: str

    lesson_plan_markdown: str
    worksheet_markdown: str
    answer_key_markdown: str
    raw_markdown: str

