"""Building model."""

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin


class Building(Base, TimestampMixin):
    """Building table."""

    __tablename__ = "buildings"

    address: Mapped[str] = mapped_column(nullable=False, index=True)
    latitude: Mapped[float] = mapped_column(nullable=False)
    longitude: Mapped[float] = mapped_column(nullable=False)

    # Relationships
    organizations: Mapped[list["Organization"]] = relationship(
        "Organization",
        back_populates="building",
        cascade="all, delete-orphan",
    )
