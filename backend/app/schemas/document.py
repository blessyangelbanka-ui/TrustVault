
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: str
    original_filename: str
    content_type: str
    file_size: int
    sha256_hash: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
