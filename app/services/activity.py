"""Activity tree utility functions."""

from sqlalchemy.orm import Session

from app.models.activity import Activity


def get_activity_with_descendants(db: Session, activity_id: int) -> set[int]:
    """
    Get activity ID and all descendant activity IDs recursively.

    Returns a set of activity IDs including the given activity and all its children.
    """
    activity_ids = {activity_id}

    def collect_children(parent_id: int):
        """Recursively collect all child activity IDs."""
        children = db.query(Activity.id).filter(Activity.parent_id == parent_id).all()
        for child_id_tuple in children:
            child_id = child_id_tuple[0]
            if child_id not in activity_ids:
                activity_ids.add(child_id)
                collect_children(child_id)

    collect_children(activity_id)
    return activity_ids
