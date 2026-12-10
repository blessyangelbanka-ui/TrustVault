
import hashlib
import json

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def record_audit(
    db: Session,
    actor_id: str | None,
    action: str,
    document_id: str | None = None,
    details: dict | None = None
):
    """Create a hash-linked audit entry."""

    previous_entry = db.scalar(
        select(AuditLog)
        .order_by(
            AuditLog.created_at.desc(),
            AuditLog.id.desc()
        )
        .limit(1)
    )

    previous_hash = (
        previous_entry.entry_hash
        if previous_entry
        else None
    )

    timestamp = datetime.now(timezone.utc)

    audit_data = {
        "actor_id": actor_id,
        "action": action,
        "document_id": document_id,
        "details": details or {},
        "previous_hash": previous_hash,
        "created_at": timestamp.isoformat()
    }

    canonical_data = json.dumps(
        audit_data,
        sort_keys=True,
        separators=(",", ":")
    )

    entry_hash = hashlib.sha256(
        canonical_data.encode("utf-8")
    ).hexdigest()

    audit_entry = AuditLog(
        actor_id=actor_id,
        document_id=document_id,
        action=action,
        details=json.dumps(details or {}),
        previous_hash=previous_hash,
        entry_hash=entry_hash,
        created_at=timestamp
    )

    db.add(audit_entry)

    return audit_entry
