"""Схемы запросов и ответов для зданий."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BuildingResponse(BaseModel):
    """Информация о здании."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Идентификатор здания")
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., description="Широта")
    longitude: float = Field(..., description="Долгота")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")


class BuildingListResponse(BaseModel):
    """Список зданий."""

    model_config = ConfigDict(from_attributes=True)

    items: list[BuildingResponse] = Field(..., description="Список зданий")
