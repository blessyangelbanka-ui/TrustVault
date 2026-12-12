from app.models.document import Document
from app.models.permission import Permission
from app.models.user import User
from app.models.document import Document
from app.models.permission import Permission
from app.models.user import User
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
@router.get("/{document_id}/shares")
def list_document_shares(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only the document owner can manage its sharing list.
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.owner_id == user.id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found or you are not the owner."
        )

    shares = (
        db.query(Permission, User)
        .join(User, Permission.shared_with_user_id == User.id)
        .filter(Permission.document_id == document_id)
        .order_by(Permission.created_at.desc())
        .all()
    )

    return [
        {
            "recipient_id": recipient.id,
            "recipient_email": recipient.email,
            "access_level": permission.access_level,
            "active": permission.revoked_at is None,
            "created_at": permission.created_at,
            "revoked_at": permission.revoked_at
        }
        for permission, recipient in shares
    ]
@router.get("/{document_id}/shares")
def get_document_shares(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.owner_id == user.id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    shares = (
        db.query(Permission, User)
        .join(User, User.id == Permission.shared_with_user_id)
        .filter(Permission.document_id == document_id)
        .order_by(Permission.created_at.desc())
        .all()
    )

    return [
        {
            "recipient_id": recipient.id,
            "recipient_name": recipient.name,
            "recipient_email": recipient.email,
            "access_level": permission.access_level,
            "active": permission.revoked_at is None,
            "created_at": permission.created_at,
            "revoked_at": permission.revoked_at
        }
        for permission, recipient in shares
    ]