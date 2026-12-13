
from pathlib import Path

from fastapi import (
    APIRouter, Depends, File, HTTPException,
    UploadFile
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.models.permission import Permission
from app.services.storage_service import (
    save_uploaded_file,
    delete_stored_file,
    get_stored_file
)
from app.services.document_service import get_owned_documents
from app.services.authorization import require_document_access
from app.services.audit_service import record_audit


router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename:
        raise HTTPException(400, "A filename is required.")

    filename = file.filename.replace("\\", "/").split("/")[-1][:255]

    if not filename:
        raise HTTPException(400, "Invalid filename.")

    stored = await save_uploaded_file(file)

    try:
        document = Document(
            owner_id=user.id,
            original_filename=filename,
            storage_key=stored["storage_key"],
            content_type=file.content_type or "application/octet-stream",
            file_size=stored["file_size"],
            sha256_hash=stored["sha256_hash"]
        )

        db.add(document)
        db.flush()

        record_audit(
            db=db,
            actor_id=user.id,
            action="upload",
            document_id=document.id,
            details={
                "filename": filename,
                "size": document.file_size,
                "sha256": document.sha256_hash
            }
        )

        db.commit()
        db.refresh(document)
        return document

    except Exception:
        db.rollback()
        delete_stored_file(stored["storage_key"])
        raise


@router.get("/", response_model=list[DocumentResponse])
def list_my_documents(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_owned_documents(db=db, owner_id=user.id)


@router.get("/{document_id}/view")
def view_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = require_document_access(
        db, document_id, user.id, "view"
    )

    if document is None:
        raise HTTPException(404, "Document not found or access denied.")

    file_path = get_stored_file(document.storage_key)

    record_audit(
        db=db,
        actor_id=user.id,
        action="view",
        document_id=document.id,
        details={"filename": document.original_filename}
    )
    db.commit()

    return FileResponse(
        path=file_path,
        media_type=document.content_type,
        filename=document.original_filename,
        content_disposition_type="inline"
    )



@router.get("/{document_id}/download")
def download_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = require_document_access(
        db, document_id, user.id, "download"
    )

    if document is None:
        raise HTTPException(404, "Document not found or download denied.")

    file_path = get_stored_file(document.storage_key)

    record_audit(
        db=db,
        actor_id=user.id,
        action="download",
        document_id=document.id,
        details={"filename": document.original_filename}
    )
    db.commit()

    return FileResponse(
        path=file_path,
        media_type="application/octet-stream",
        filename=document.original_filename,
        content_disposition_type="attachment"
    )


@router.get("/shared-with-me")
def get_shared_documents(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    results = (
        db.query(Document, Permission)
        .join(
            Permission,
            Permission.document_id == Document.id
        )
        .filter(
            Permission.shared_with_user_id == user.id,
            Permission.revoked_at.is_(None)
        )
        .order_by(Document.created_at.desc())
        .all()
    )

    return [
        {
            "id": document.id,
            "original_filename": document.original_filename,
            "content_type": document.content_type,
            "file_size": document.file_size,
            "created_at": document.created_at,
            "access_level": permission.access_level
        }
        for document, permission in results
    ]
