from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Affectation(Base):
    __tablename__ = "affectations"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_client: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    id_gestionnaire: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    date_affectation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
