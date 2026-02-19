"""Схемы запросов и ответов для видов деятельности."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ActivityResponse(BaseModel):
    """Информация о виде деятельности с вложенными дочерними элементами."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Идентификатор вида деятельности")
    name: str = Field(..., description="Название вида деятельности")
    parent_id: int | None = Field(None, description="Идентификатор родительского вида деятельности")
    level: int = Field(..., description="Уровень вложенности (1-3)")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
    children: list["ActivityResponse"] = Field(default_factory=list, description="Дочерние виды деятельности")


# Update forward reference
ActivityResponse.model_rebuild()


class ActivityListResponse(BaseModel):
    """Список видов деятельности."""

    model_config = ConfigDict(from_attributes=True)

    items: list[ActivityResponse] = Field(..., description="Список видов деятельности")
