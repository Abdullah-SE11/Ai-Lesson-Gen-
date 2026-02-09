from __future__ import annotations

import json
import logging
from functools import lru_cache
from typing import Any

import firebase_admin
from firebase_admin import auth, credentials

from app.settings import settings

log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_firebase_app() -> firebase_admin.App:
    """
    Initialize Firebase Admin exactly once.

    In Cloud Run, prefer providing service account JSON via Secret Manager and
    injecting it into FIREBASE_SERVICE_ACCOUNT_JSON.
    """
    if firebase_admin._apps:
        # Already initialized elsewhere.
        return firebase_admin.get_app()

    if settings.firebase_service_account_json:
        try:
            info: dict[str, Any] = json.loads(settings.firebase_service_account_json)
        except json.JSONDecodeError as e:
            raise RuntimeError("Invalid FIREBASE_SERVICE_ACCOUNT_JSON") from e

        cred = credentials.Certificate(info)
        return firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id})

    # Fallback: use application default credentials (works on GCP if service account is set).
    log.warning("Initializing Firebase with application default credentials (no service account JSON provided).")
    return firebase_admin.initialize_app(options={"projectId": settings.firebase_project_id})


def verify_id_token(id_token: str) -> dict[str, Any]:
    get_firebase_app()
    return auth.verify_id_token(id_token)

