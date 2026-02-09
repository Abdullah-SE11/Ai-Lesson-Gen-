from __future__ import annotations

import logging

import stripe
from fastapi import APIRouter, Header, HTTPException, Request
from sqlmodel import Session, select

from app.db import session_context
from app.models import User
from app.settings import settings
from app.stripe.service import apply_pro_entitlement, revoke_pro_entitlement

log = logging.getLogger(__name__)

router = APIRouter(prefix="/stripe")


@router.post("/webhook")
async def stripe_webhook(request: Request, stripe_signature: str | None = Header(default=None)) -> dict:
    if not settings.stripe_webhook_secret or not settings.stripe_secret_key:
        raise HTTPException(status_code=500, detail="Stripe is not configured.")

    payload = await request.body()
    sig_header = stripe_signature or request.headers.get("Stripe-Signature")
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.stripe_webhook_secret)
    except Exception:
        log.info("Invalid Stripe webhook signature", exc_info=True)
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_type = event.get("type")
    obj = (event.get("data") or {}).get("object") or {}

    with session_context() as session:
        _handle_event(session, event_type, obj)
        session.commit()

    return {"received": True}


def _handle_event(session: Session, event_type: str | None, obj: dict) -> None:
    if event_type == "checkout.session.completed":
        customer_id = obj.get("customer")
        subscription_id = obj.get("subscription")
        metadata = obj.get("metadata") or {}
        uid = metadata.get("firebase_uid")
        if not uid:
            return

        user = session.get(User, uid)
        if user is None:
            user = User(uid=uid)
            session.add(user)
            session.commit()
            session.refresh(user)

        apply_pro_entitlement(user, customer_id=customer_id, subscription_id=subscription_id)
        session.add(user)
        return

    if event_type in ("customer.subscription.updated", "customer.subscription.deleted"):
        subscription_id = obj.get("id")
        if not subscription_id:
            return

        stmt = select(User).where(User.stripe_subscription_id == subscription_id)
        user = session.exec(stmt).first()
        if not user:
            return

        status_val = (obj.get("status") or "").lower()
        if event_type == "customer.subscription.deleted" or status_val in ("canceled", "unpaid", "incomplete_expired"):
            revoke_pro_entitlement(user)
        else:
            # Keep pro if active/trialing/past_due etc.
            apply_pro_entitlement(user, customer_id=user.stripe_customer_id, subscription_id=subscription_id)

        session.add(user)
        return

