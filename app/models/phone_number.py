"""PhoneNumber model."""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin


class PhoneNumber(Base, TimestampMixin):
    """PhoneNumber table."""

    __tablename__ = "phone_numbers"

    phone: Mapped[str] = mapped_column(nullable=False, index=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization",
        back_populates="phone_numbers",
    )
