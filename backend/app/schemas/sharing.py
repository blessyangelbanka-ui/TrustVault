
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class ShareRequest(BaseModel):
    recipient_email: EmailStr
    access_level: Literal["view", "download"]


class ShareResponse(BaseModel):
    message: str
    document_id: str
    recipient_email: EmailStr
    access_level: Literal["view", "download"]
    active: bool


class RevokeResponse(BaseModel):
    message: str
    document_id: str
    recipient_email: EmailStr
    active: bool
