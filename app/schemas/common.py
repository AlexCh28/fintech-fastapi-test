"""Common Pydantic schemas."""

from pydantic import BaseModel


class Message(BaseModel):
    """Generic message response."""

    detail: str


class PaginatedMeta(BaseModel):
    """Metadata for paginated list responses."""

    total: int
    limit: int
    offset: int
