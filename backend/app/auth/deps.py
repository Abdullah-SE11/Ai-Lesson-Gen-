from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status

from app.auth.models import AuthedUser


def get_current_user(request: Request) -> AuthedUser:
    user = getattr(request.state, "user", None)
    if not isinstance(user, AuthedUser):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return user


CurrentUser = Depends(get_current_user)

