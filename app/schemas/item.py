"""Item request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ItemBase(BaseModel):
    """Shared item fields."""

    title: str
    description: str | None = None


class ItemCreate(ItemBase):
    """Create item request."""

    pass


class ItemUpdate(BaseModel):
    """Update item request (partial)."""

    title: str | None = None
    description: str | None = None


class ItemResponse(ItemBase):
    """Item response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
