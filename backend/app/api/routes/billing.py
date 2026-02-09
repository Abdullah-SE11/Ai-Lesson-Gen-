from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session

from app.auth.deps import get_current_user
from app.auth.models import AuthedUser
from app.db import get_session
from app.models import User
from app.stripe.service import create_billing_portal_session, create_checkout_session

router = APIRouter(prefix="/billing")


class CheckoutResponse(BaseModel):
    url: str


@router.post("/create-checkout", response_model=CheckoutResponse)
def create_checkout(
    authed: AuthedUser = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> CheckoutResponse:
    # Ensure user exists
    user = session.get(User, authed.uid)
    if user is None:
        user = User(uid=authed.uid, email=authed.email)
        session.add(user)
        session.commit()
        session.refresh(user)

    s = create_checkout_session(uid=user.uid, email=user.email)
    return CheckoutResponse(url=s.url)


@router.post("/create-portal", response_model=CheckoutResponse)
def create_portal(
    authed: AuthedUser = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> CheckoutResponse:
    user = session.get(User, authed.uid)
    if not user or not user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="No Stripe customer found for user.")

    portal = create_billing_portal_session(customer_id=user.stripe_customer_id)
    return CheckoutResponse(url=portal.url)

