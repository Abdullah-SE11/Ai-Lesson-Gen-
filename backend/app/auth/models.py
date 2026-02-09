from __future__ import annotations

from pydantic import BaseModel


class AuthedUser(BaseModel):
    uid: str
    email: str | None = None
    name: str | None = None

