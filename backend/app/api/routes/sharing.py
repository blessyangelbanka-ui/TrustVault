
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user

from app.models.user import User

from app.schemas.sharing import (
    ShareRequest,
    ShareResponse,
    RevokeResponse
)

from app.services.sharing_service import (
    share_document,
    revoke_document_access
)


router = APIRouter(
    prefix="/documents",
    tags=["Document Sharing"]
)


@router.post("/{document_id}/share", response_model=ShareResponse)
def share_document_endpoint(
    document_id: str,
    data: ShareRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        permission, recipient = share_document(
            db=db,
            owner_id=user.id,
            document_id=document_id,
            recipient_email=str(data.recipient_email).lower(),
            access_level=data.access_level
        )

        db.commit()

        return ShareResponse(
            message="Document shared successfully.",
            document_id=document_id,
            recipient_email=recipient.email,
            access_level=permission.access_level,
            active=permission.revoked_at is None
        )

    except Exception:
        db.rollback()
        raise


@router.delete(
    "/{document_id}/share/{recipient_id}",
    response_model=RevokeResponse
)
def revoke_document_endpoint(
    document_id: str,
    recipient_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        permission, recipient = revoke_document_access(
            db=db,
            owner_id=user.id,
            document_id=document_id,
            recipient_id=recipient_id
        )

        db.commit()

        return RevokeResponse(
            message="Document access revoked successfully.",
            document_id=document_id,
            recipient_email=recipient.email,
            active=permission.revoked_at is None
        )

    except Exception:
        db.rollback()
        raise
