"""Схемы запросов и ответов для номеров телефонов."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PhoneNumberResponse(BaseModel):
    """Информация о номере телефона."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Идентификатор номера телефона")
    phone: str = Field(..., description="Номер телефона")
    organization_id: int = Field(..., description="Идентификатор организации")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
