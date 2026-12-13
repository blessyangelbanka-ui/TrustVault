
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
        .join(Permission, Permission.document_id == Document.id)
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
