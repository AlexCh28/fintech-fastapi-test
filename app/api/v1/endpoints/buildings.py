"""Endpoints для работы со зданиями."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, verify_api_key
from app.models.building import Building
from app.schemas.building import BuildingListResponse, BuildingResponse

router = APIRouter()


@router.get("", response_model=BuildingListResponse, summary="Список зданий")
def list_buildings(
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> BuildingListResponse:
    """Получить список всех зданий."""
    buildings = db.query(Building).order_by(Building.id).all()
    return BuildingListResponse(items=[BuildingResponse.model_validate(b) for b in buildings])
