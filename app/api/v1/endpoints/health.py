"""Endpoint проверки работоспособности."""

from fastapi import APIRouter

from app.schemas.common import Message

router = APIRouter()


@router.get("", response_model=Message, summary="Проверка работоспособности")
def health() -> Message:
    """Возвращает статус работоспособности сервиса."""
    return Message(detail="ok")
