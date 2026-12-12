
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.permission import Permission


def get_document_access(
    db: Session,
    document_id: str,
    user_id: str
):
    """
    Return the document and the current user's access level.

    Access is checked against the database on every request.
    """
    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if not document:
        return None, None

    # Document owners always retain full access.
    if document.owner_id == user_id:
        return document, "owner"

    # Check the latest active permission.
    permission = (
        db.query(Permission)
        .filter(
            Permission.document_id == document_id,
            Permission.shared_with_user_id == user_id,
            Permission.revoked_at.is_(None)
        )
        .first()
    )

    if not permission:
        return document, None

    return document, permission.access_level


def require_document_access(
    db: Session,
    document_id: str,
    user_id: str,
    required_level: str
):
    """
    Enforce view/download permissions.
    Owners can perform both operations.
    Download permission also allows viewing.
    """
    document, access_level = get_document_access(
        db=db,
        document_id=document_id,
        user_id=user_id
    )

    if document is None:
        return None

    if access_level == "owner":
        return document

    if required_level == "view":
        if access_level in ("view", "download"):
            return document

    if required_level == "download":
        if access_level == "download":
            return document

    return None
