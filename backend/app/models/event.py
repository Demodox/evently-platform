from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from sqlalchemy import (
    String,
    DateTime,
    Numeric,
    Integer,
    CheckConstraint,
    ForeignKey,
)

class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("ticket_price >= 0", name="ck_event_price_nonnegative"),
        CheckConstraint("total_seats >= 1", name="ck_event_total_seats_positive"),
        CheckConstraint("available_seats >= 0", name="ck_event_available_nonnegative"),
        CheckConstraint("available_seats <= total_seats", name="ck_event_available_lte_total"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    event_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    venue: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    category: Mapped[str] = mapped_column(
            String(50),
            ForeignKey("categories.name", ondelete="RESTRICT"),
            index=True,
            nullable=False,
        )
    event_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    total_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    available_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    category_ref = relationship("Category", back_populates="events")
    bookings = relationship("Booking", back_populates="event")
