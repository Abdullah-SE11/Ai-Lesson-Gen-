from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.auth.deps import get_current_user
from app.auth.models import AuthedUser
from app.db import get_session
from app.models import GeneratedArtifact

router = APIRouter()


@router.get("/history", response_model=list[GeneratedArtifact])
def history(
    authed: AuthedUser = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> list[GeneratedArtifact]:
    stmt = (
        select(GeneratedArtifact)
        .where(GeneratedArtifact.uid == authed.uid)
        .order_by(GeneratedArtifact.created_at.desc())
        .limit(50)
    )
    return list(session.exec(stmt).all())

