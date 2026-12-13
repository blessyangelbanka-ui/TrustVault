
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.security import (
    hash_password,
    verify_password,
    hash_token
)
from app.core.config import settings

from app.models.user import User
from app.models.session import UserSession

from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    AuthResponse,
    UserResponse
)

from app.services.authentication import create_user_session
from app.services.audit_service import record_audit
from app.api.dependencies import get_current_user


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=AuthResponse)
def signup(
    data: SignupRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    existing_user = db.scalar(
        select(User).where(
            User.email == data.email.lower()
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Unable to create account with these details."
        )

    user = User(
        name=data.name,
        email=data.email.lower(),
        password_hash=hash_password(data.password)
    )

    try:
        db.add(user)
        db.flush()

        csrf_token = create_user_session(
            db,
            user.id,
            response
        )

        record_audit(
            db,
            actor_id=user.id,
            action="signup",
            details={"email": user.email}
        )

        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to create account."
        )

    except Exception:
        db.rollback()
        raise

    return AuthResponse(
        message="Account created successfully.",
        user=UserResponse(
            id=user.id,
            name=user.name,
            email=user.email
        ),
        csrf_token=csrf_token
    )


@router.post("/login", response_model=AuthResponse)
def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    user = db.scalar(
        select(User).where(
            User.email == data.email.lower()
        )
    )

    if (
        not user
        or not user.is_active
        or not verify_password(
            data.password,
            user.password_hash
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    csrf_token = create_user_session(
        db,
        user.id,
        response
    )

    record_audit(
        db,
        actor_id=user.id,
        action="login"
    )

    db.commit()

    return AuthResponse(
        message="Login successful.",
        user=UserResponse(
            id=user.id,
            name=user.name,
            email=user.email
        ),
        csrf_token=csrf_token
    )


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    raw_token = request.cookies.get(
        settings.SESSION_COOKIE_NAME
    )

    session_record = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == hash_token(raw_token)
        )
    )

    if session_record and not session_record.revoked_at:
        session_record.revoked_at = datetime.now(timezone.utc)

        record_audit(
            db,
            actor_id=user.id,
            action="logout"
        )

        db.commit()

    
    response.delete_cookie(
        key=settings.SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="none" if settings.ENVIRONMENT == "production" else "lax"
    )


    return {"message": "Logged out successfully."}


@router.get("/me", response_model=UserResponse)
def get_profile(
    user: User = Depends(get_current_user)
):
    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email
    )
