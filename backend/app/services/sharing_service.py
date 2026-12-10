
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.permission import Permission
from app.models.user import User
from app.services.audit_service import record_audit


def share_document(
    db: Session,
    owner_id: str,
    document_id: str,
    recipient_email: str,
    access_level: str
):
    # Only the actual owner can share this document.
    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.owner_id == owner_id
        )
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found or sharing not permitted."
        )

    recipient = db.scalar(
        select(User).where(
            User.email == recipient_email.lower(),
            User.is_active.is_(True)
        )
    )

    if not recipient:
        raise HTTPException(
            status_code=404,
            detail="Recipient account not found."
        )

    if recipient.id == owner_id:
        raise HTTPException(
            status_code=400,
            detail="You cannot share a document with yourself."
        )

    permission = db.scalar(
        select(Permission).where(
            Permission.document_id == document_id,
            Permission.shared_with_user_id == recipient.id
        )
    )

    if permission:
        permission.access_level = access_level
        permission.revoked_at = None
    else:
        permission = Permission(
            document_id=document_id,
            shared_with_user_id=recipient.id,
            access_level=access_level
        )
        db.add(permission)

    db.flush()

    record_audit(
        db=db,
        actor_id=owner_id,
        action="share",
        document_id=document_id,
        details={
            "recipient_id": recipient.id,
            "recipient_email": recipient.email,
            "access_level": access_level
        }
    )

    return permission, recipient


def revoke_document_access(
    db: Session,
    owner_id: str,
    document_id: str,
    recipient_id: str
):
    # Verify that the requester owns the document.
    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.owner_id == owner_id
        )
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found or revocation not permitted."
        )

    permission = db.scalar(
        select(Permission).where(
            Permission.document_id == document_id,
            Permission.shared_with_user_id == recipient_id
        )
    )

    if not permission or permission.revoked_at is not None:
        raise HTTPException(
            status_code=404,
            detail="Active sharing permission not found."
        )

    recipient = db.get(User, recipient_id)

    permission.revoked_at = datetime.now(timezone.utc)

    db.flush()

    record_audit(
        db=db,
        actor_id=owner_id,
        action="revoke",
        document_id=document_id,
        details={
            "recipient_id": recipient_id,
            "recipient_email": recipient.email if recipient else None
        }
    )

    return permission, recipient
