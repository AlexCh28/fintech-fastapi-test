"""Organization model."""

from sqlalchemy import ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin

# Association table for many-to-many relationship
organization_activities = Table(
    "organization_activities",
    Base.metadata,
    Column("organization_id", ForeignKey("organizations.id", ondelete="CASCADE"), primary_key=True),
    Column("activity_id", ForeignKey("activities.id", ondelete="CASCADE"), primary_key=True),
)


class Organization(Base, TimestampMixin):
    """Organization table."""

    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(nullable=False, index=True)
    building_id: Mapped[int] = mapped_column(
        ForeignKey("buildings.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # Relationships
    building: Mapped["Building"] = relationship(
        "Building",
        back_populates="organizations",
    )
    activities: Mapped[list["Activity"]] = relationship(
        "Activity",
        secondary=organization_activities,
        back_populates="organizations",
    )
    phone_numbers: Mapped[list["PhoneNumber"]] = relationship(
        "PhoneNumber",
        back_populates="organization",
        cascade="all, delete-orphan",
    )
