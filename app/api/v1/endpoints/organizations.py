"""Endpoints для работы с организациями."""

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_db, verify_api_key
from app.models.building import Building
from app.models.organization import Organization
from app.schemas.organization import OrganizationListResponse, OrganizationResponse
from app.services.activity import get_activity_with_descendants
from app.services.geospatial import haversine_distance, is_point_in_rectangle

router = APIRouter()


@router.get("", response_model=OrganizationListResponse, summary="Список всех организаций")
def get_all_organizations(
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Получить список всех организаций."""
    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .order_by(Organization.name)
        .all()
    )
    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in organizations]
    )


@router.get("/by-building/{building_id}", response_model=OrganizationListResponse, summary="Организации по зданию")
def get_organizations_by_building(
    building_id: int = Path(..., description="Идентификатор здания"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Получить список всех организаций, находящихся в конкретном здании."""
    # Verify building exists
    building = db.get(Building, building_id)
    if building is None:
        raise HTTPException(status_code=404, detail="Здание не найдено")

    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .filter(Organization.building_id == building_id)
        .order_by(Organization.name)
        .all()
    )
    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in organizations]
    )


@router.get("/by-activity/{activity_id}", response_model=OrganizationListResponse, summary="Организации по деятельности")
def get_organizations_by_activity(
    activity_id: int = Path(..., description="Идентификатор вида деятельности"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Получить список всех организаций, которые относятся к указанному виду деятельности."""
    from app.models.activity import Activity

    # Verify activity exists
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail="Деятельность не найдена")

    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .join(Organization.activities)
        .filter(Activity.id == activity_id)
        .order_by(Organization.name)
        .all()
    )
    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in organizations]
    )


@router.get("/by-radius", response_model=OrganizationListResponse, summary="Организации по радиусу")
def get_organizations_by_radius(
    lat: float = Query(..., description="Широта центральной точки"),
    lon: float = Query(..., description="Долгота центральной точки"),
    radius_km: float = Query(..., description="Радиус поиска в километрах", gt=0),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Получить список организаций, которые находятся в заданном радиусе относительно указанной точки на карте."""
    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .join(Building)
        .all()
    )

    # Filter organizations by distance
    filtered_orgs = []
    for org in organizations:
        distance = haversine_distance(lat, lon, org.building.latitude, org.building.longitude)
        if distance <= radius_km:
            filtered_orgs.append(org)

    # Sort by distance
    filtered_orgs.sort(
        key=lambda org: haversine_distance(lat, lon, org.building.latitude, org.building.longitude)
    )

    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in filtered_orgs]
    )


@router.get("/by-rectangle", response_model=OrganizationListResponse, summary="Организации по прямоугольнику")
def get_organizations_by_rectangle(
    lat: float = Query(..., description="Широта центра прямоугольной области"),
    lon: float = Query(..., description="Долгота центра прямоугольной области"),
    width_km: float = Query(..., description="Ширина прямоугольной области в километрах", gt=0),
    height_km: float = Query(..., description="Высота прямоугольной области в километрах", gt=0),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Получить список организаций, которые находятся в заданной прямоугольной области относительно указанной точки на карте."""
    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .join(Building)
        .all()
    )

    # Filter organizations by rectangle
    filtered_orgs = [
        org
        for org in organizations
        if is_point_in_rectangle(
            org.building.latitude,
            org.building.longitude,
            lat,
            lon,
            width_km,
            height_km,
        )
    ]

    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in filtered_orgs]
    )


@router.get("/search-by-activity", response_model=OrganizationListResponse, summary="Поиск организаций по деятельности")
def search_organizations_by_activity(
    activity_id: int = Query(..., description="Идентификатор вида деятельности для поиска"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Поиск организаций по виду деятельности с учетом вложенности (включая дочерние виды деятельности)."""
    from app.models.activity import Activity

    # Verify activity exists
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail="Деятельность не найдена")

    # Get activity ID and all descendant IDs
    activity_ids = get_activity_with_descendants(db, activity_id)

    # Find organizations with any of these activities
    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .join(Organization.activities)
        .filter(Activity.id.in_(activity_ids))
        .distinct()
        .order_by(Organization.name)
        .all()
    )

    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in organizations]
    )


@router.get("/search-by-name", response_model=OrganizationListResponse, summary="Поиск организаций по названию")
def search_organizations_by_name(
    name: str = Query(..., description="Название организации для поиска", min_length=1),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationListResponse:
    """Поиск организаций по названию (регистронезависимый частичный поиск)."""
    organizations = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .filter(Organization.name.ilike(f"%{name}%"))
        .order_by(Organization.name)
        .all()
    )

    return OrganizationListResponse(
        items=[OrganizationResponse.model_validate(org) for org in organizations]
    )


@router.get("/{organization_id}", response_model=OrganizationResponse, summary="Получить организацию")
def get_organization(
    organization_id: int = Path(..., description="Идентификатор организации"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> OrganizationResponse:
    """Получить информацию об организации по её идентификатору."""
    organization = (
        db.query(Organization)
        .options(
            joinedload(Organization.building),
            joinedload(Organization.activities),
            joinedload(Organization.phone_numbers),
        )
        .filter(Organization.id == organization_id)
        .first()
    )
    if organization is None:
        raise HTTPException(status_code=404, detail="Организация не найдена")
    return OrganizationResponse.model_validate(organization)
