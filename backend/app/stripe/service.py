from __future__ import annotations

from datetime import timedelta

import stripe

from app.models import User, now_utc
from app.settings import settings


def _init_stripe() -> None:
    if not settings.stripe_secret_key:
        raise RuntimeError("STRIPE_SECRET_KEY is not set")
    stripe.api_key = settings.stripe_secret_key


def create_checkout_session(*, uid: str, email: str | None) -> stripe.checkout.Session:
    _init_stripe()
    if not settings.stripe_price_id:
        raise RuntimeError("STRIPE_PRICE_ID is not set")

    success_url = f"{settings.frontend_base_url}/#/billing?success=1"
    cancel_url = f"{settings.frontend_base_url}/#/billing?canceled=1"

    return stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": settings.stripe_price_id, "quantity": 1}],
        success_url=success_url,
        cancel_url=cancel_url,
        customer_email=email,
        metadata={"firebase_uid": uid},
    )


def create_billing_portal_session(*, customer_id: str) -> stripe.billing_portal.Session:
    _init_stripe()
    return stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=f"{settings.frontend_base_url}/#/billing",
    )


def apply_pro_entitlement(user: User, *, customer_id: str | None, subscription_id: str | None) -> None:
    now = now_utc()
    user.is_pro = True
    user.monthly_quota = 1000
    user.used_this_period = 0
    user.period_start = now
    user.period_end = now + timedelta(days=30)
    if customer_id:
        user.stripe_customer_id = customer_id
    if subscription_id:
        user.stripe_subscription_id = subscription_id


def revoke_pro_entitlement(user: User) -> None:
    now = now_utc()
    user.is_pro = False
    user.monthly_quota = 10
    user.used_this_period = 0
    user.period_start = now
    user.period_end = now + timedelta(days=30)
    user.stripe_subscription_id = None
