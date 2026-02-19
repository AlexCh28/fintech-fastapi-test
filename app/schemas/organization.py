"""Схемы запросов и ответов для организаций."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.activity import ActivityResponse
from app.schemas.building import BuildingResponse
from app.schemas.phone_number import PhoneNumberResponse


class OrganizationResponse(BaseModel):
    """Информация об организации с связанными сущностями."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Идентификатор организации")
    name: str = Field(..., description="Название организации")
    building_id: int = Field(..., description="Идентификатор здания")
    building: BuildingResponse = Field(..., description="Информация о здании")
    activities: list[ActivityResponse] = Field(..., description="Список видов деятельности")
    phone_numbers: list[PhoneNumberResponse] = Field(..., description="Список номеров телефонов")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")


class OrganizationListResponse(BaseModel):
    """Список организаций."""

    model_config = ConfigDict(from_attributes=True)

    items: list[OrganizationResponse] = Field(..., description="Список организаций")
