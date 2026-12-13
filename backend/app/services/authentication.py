
from datetime import datetime, timedelta, timezone

from fastapi import Response
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    generate_session_token,
    generate_csrf_token,
    hash_token
)
from app.models.session import UserSession


def create_user_session(
    db: Session,
    user_id: str,
    response: Response
) -> str:
    """Create a secure server-side session."""

    raw_token = generate_session_token()
    csrf_token = generate_csrf_token()

    expires_at = datetime.now(timezone.utc) + timedelta(
        hours=settings.SESSION_EXPIRE_HOURS
    )

    user_session = UserSession(
        user_id=user_id,
        token_hash=hash_token(raw_token),
        csrf_token=csrf_token,
        expires_at=expires_at
    )

    db.add(user_session)

    is_production = settings.ENVIRONMENT == "production"

    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=is_production,
        samesite="none" if is_production else "lax",
        max_age=settings.SESSION_EXPIRE_HOURS * 3600,
        path="/"
    )

    return csrf_token
