"""Endpoints для работы с видами деятельности."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, verify_api_key
from app.models.activity import Activity
from app.schemas.activity import ActivityListResponse, ActivityResponse

router = APIRouter()


def build_activity_tree(activities: list[Activity]) -> list[ActivityResponse]:
    """Построить древовидную структуру видов деятельности."""
    # Create a dictionary for quick lookup
    activity_dict: dict[int, ActivityResponse] = {}
    
    # First pass: create all ActivityResponse objects without children
    for activity in activities:
        activity_dict[activity.id] = ActivityResponse(
            id=activity.id,
            name=activity.name,
            parent_id=activity.parent_id,
            level=activity.level,
            created_at=activity.created_at,
            updated_at=activity.updated_at,
            children=[],
        )

    # Second pass: build tree structure
    root_activities = []
    for activity in activities:
        activity_response = activity_dict[activity.id]
        if activity.parent_id is None:
            root_activities.append(activity_response)
        else:
            parent_response = activity_dict.get(activity.parent_id)
            if parent_response:
                parent_response.children.append(activity_response)

    return root_activities


@router.get("", response_model=ActivityListResponse, summary="Список деятельностей")
def list_activities(
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
) -> ActivityListResponse:
    """Получить список всех видов деятельности в древовидной структуре."""
    activities = db.query(Activity).order_by(Activity.level, Activity.name).all()
    tree = build_activity_tree(activities)
    return ActivityListResponse(items=tree)
