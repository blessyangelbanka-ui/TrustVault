
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document


def get_owned_documents(
    db: Session,
    owner_id: str
):
    """Return only documents belonging to the logged-in owner."""

    statement = (
        select(Document)
        .where(Document.owner_id == owner_id)
        .order_by(Document.created_at.desc())
    )

    return db.scalars(statement).all()


def get_owned_document(
    db: Session,
    document_id: str,
    owner_id: str
):
    """
    Find a document only when it belongs to the
    currently authenticated user.
    """

    statement = select(Document).where(
        Document.id == document_id,
        Document.owner_id == owner_id
    )

    return db.scalar(statement)
