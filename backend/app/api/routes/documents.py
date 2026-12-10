
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.models.document import Document

from app.schemas.document import DocumentResponse

from app.services.storage_service import (
    save_uploaded_file,
    delete_stored_file
)

from app.services.document_service import get_owned_documents
from app.services.audit_service import record_audit


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="A filename is required."
        )

    # Remove any directory information from the filename.
    original_filename = (
        file.filename.replace("\\", "/").split("/")[-1][:255]
    )

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    # Save the actual file in private storage.
    stored_file = await save_uploaded_file(file)

    try:
        document = Document(
            owner_id=user.id,
            original_filename=original_filename,
            storage_key=stored_file["storage_key"],
            content_type=file.content_type or "application/octet-stream",
            file_size=stored_file["file_size"],
            sha256_hash=stored_file["sha256_hash"]
        )

        db.add(document)
        db.flush()

        # Record the upload in the audit log.
        record_audit(
            db=db,
            actor_id=user.id,
            action="upload",
            document_id=document.id,
            details={
                "filename": original_filename,
                "size": document.file_size,
                "sha256": document.sha256_hash
            }
        )

        db.commit()
        db.refresh(document)

        return document

    except Exception:
        db.rollback()
        delete_stored_file(stored_file["storage_key"])
        raise


@router.get("/", response_model=list[DocumentResponse])
def list_my_documents(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_owned_documents(
        db=db,
        owner_id=user.id
    )
