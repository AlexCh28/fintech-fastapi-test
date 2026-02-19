"""Общие Pydantic схемы."""

from pydantic import BaseModel, Field


class Message(BaseModel):
    """Общий ответ с сообщением."""

    detail: str = Field(..., description="Текст сообщения")


class PaginatedMeta(BaseModel):
    """Метаданные для пагинированных списков."""

    total: int = Field(..., description="Общее количество элементов")
    limit: int = Field(..., description="Лимит элементов на странице")
    offset: int = Field(..., description="Смещение для пагинации")
