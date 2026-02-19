"""Item model (example CRUD entity)."""

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.base import TimestampMixin


class Item(Base, TimestampMixin):
    """Example item table."""

    __tablename__ = "items"

    title: Mapped[str] = mapped_column(nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(default=None)
