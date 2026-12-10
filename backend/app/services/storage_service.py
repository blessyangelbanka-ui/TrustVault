
import hashlib
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.core.config import settings


# Files are stored outside the public frontend directory.
STORAGE_ROOT = (
    Path(__file__).resolve().parents[2] / "private_storage"
)


async def save_uploaded_file(upload: UploadFile) -> dict:
    STORAGE_ROOT.mkdir(parents=True, exist_ok=True)

    storage_key = f"{uuid.uuid4().hex}.vault"
    destination = STORAGE_ROOT / storage_key

    file_hash = hashlib.sha256()
    total_size = 0
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    try:
        with destination.open("wb") as output:
            while True:
                chunk = await upload.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the maximum upload size."
                    )

                file_hash.update(chunk)
                output.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty files are not allowed."
            )

        return {
            "storage_key": storage_key,
            "file_size": total_size,
            "sha256_hash": file_hash.hexdigest()
        }

    except Exception:
        destination.unlink(missing_ok=True)
        raise

    finally:
        await upload.close()


def delete_stored_file(storage_key: str) -> None:
    if Path(storage_key).name != storage_key:
        raise ValueError("Invalid storage key.")

    (STORAGE_ROOT / storage_key).unlink(missing_ok=True)


def get_stored_file(storage_key: str) -> Path:
    if Path(storage_key).name != storage_key:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = STORAGE_ROOT / storage_key

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return file_path
