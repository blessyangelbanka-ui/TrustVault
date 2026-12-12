
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.session import get_db
from app.models.audit_log import AuditLog
from app.models.document import Document

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("/{document_id}")
def get_document_audit(
    document_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.owner_id == current_user.id
        )
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    logs = db.scalars(
        select(AuditLog)
        .where(AuditLog.document_id == document_id)
        .order_by(AuditLog.created_at.desc())
    ).all()

    return [
        {
            "id": str(log.id),
            "actor_id": str(log.actor_id) if log.actor_id else None,
            "document_id": str(log.document_id) if log.document_id else None,
            "action": log.action,
            "details": log.details,
            "previous_hash": log.previous_hash,
            "entry_hash": log.entry_hash,
            "created_at": log.created_at
        }
        for log in logs
    ]
