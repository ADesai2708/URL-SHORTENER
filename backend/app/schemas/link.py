from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime


class LinkCreate(BaseModel):
    long_url: HttpUrl
    expires_at: Optional[datetime] = None


class LinkResponse(BaseModel):
    id: int
    code: str
    long_url: str
    short_url: str
    expires_at: Optional[datetime]
    created_at: Optional[datetime]