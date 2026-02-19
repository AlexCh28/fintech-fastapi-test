"""Activity model with tree structure."""

from sqlalchemy import ForeignKey, Integer, event, select, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin


class Activity(Base, TimestampMixin):
    """Activity table with self-referential tree structure."""

    __tablename__ = "activities"

    name: Mapped[str] = mapped_column(nullable=False, index=True)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("activities.id"),
        nullable=True,
        index=True,
    )
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # Self-referential relationship
    parent: Mapped["Activity | None"] = relationship(
        "Activity",
        remote_side="Activity.id",
        back_populates="children",
    )
    children: Mapped[list["Activity"]] = relationship(
        "Activity",
        back_populates="parent",
        cascade="all, delete-orphan",
    )

    # Many-to-many with organizations
    organizations: Mapped[list["Organization"]] = relationship(
        "Organization",
        secondary="organization_activities",
        back_populates="activities",
    )


@event.listens_for(Activity, "before_insert")
@event.listens_for(Activity, "before_update")
def calculate_level(mapper, connection, target):
    """Calculate activity level based on parent hierarchy."""
    if target.parent_id is None:
        target.level = 1
    else:
        # Get parent level from database using connection
        stmt = select(Activity.level).where(Activity.id == target.parent_id)
        result = connection.execute(stmt)
        parent_level = result.scalar_one_or_none()
        if parent_level is not None:
            target.level = parent_level + 1
            if target.level > 3:
                raise ValueError("Maximum activity nesting level is 3")
        else:
            target.level = 1
