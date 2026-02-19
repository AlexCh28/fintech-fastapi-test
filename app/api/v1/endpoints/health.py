"""Health check endpoint."""

from fastapi import APIRouter

from app.schemas.common import Message

router = APIRouter()


@router.get("", response_model=Message)
def health() -> Message:
    """Return health status."""
    return Message(detail="ok")
