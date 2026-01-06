from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional


class AuditBase(BaseModel):
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True
