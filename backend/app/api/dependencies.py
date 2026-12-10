
import secrets

from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.config import settings
from app.core.security import hash_token
from app.models.session import UserSession
from app.models.user import User


def get_current_user(
    request: Request,
    x_csrf_token: str | None = Header(
        default=None,
        alias="X-CSRF-Token"
    ),
    db: Session = Depends(get_db)
):
    raw_token = request.cookies.get(
        settings.SESSION_COOKIE_NAME
    )

    if not raw_token:
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    session_record = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == hash_token(raw_token)
        )
    )

    if not session_record or session_record.revoked_at:
        raise HTTPException(
            status_code=401,
            detail="Invalid or revoked session."
        )

    expires_at = session_record.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=401,
            detail="Session expired."
        )

    user = db.get(User, session_record.user_id)

    if not user or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="User account is unavailable."
        )

    if request.method not in ("GET", "HEAD", "OPTIONS"):
        if (
            not x_csrf_token
            or not secrets.compare_digest(
                x_csrf_token,
                session_record.csrf_token
            )
        ):
            raise HTTPException(
                status_code=403,
                detail="CSRF validation failed."
            )

    return user
