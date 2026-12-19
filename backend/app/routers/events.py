from datetime import datetime
from decimal import Decimal
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.dependencies import require_admin, get_current_user
from app.models.user import User
from app.schemas.event import EventCreate, EventUpdate, EventOut, AddSeatsRequest
from app.schemas.booking import BookRequest, BookingOut
from app.services import event_service, booking_service
from fastapi import Header

router = APIRouter(prefix="/api/events", tags=["Events"])

@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return event_service.search_events(db)

@router.get("/search", response_model=list[EventOut])
def search_events(name: str | None = None, venue: str | None = None,
                  category: str | None = None, start_date: datetime | None = None,
                  end_date: datetime | None = None, min_price: Decimal | None = Query(default=None, ge=0),
                  max_price: Decimal | None = Query(default=None, ge=0), db: Session = Depends(get_db)):
    return event_service.search_events(db, name, venue, category, start_date, end_date, min_price, max_price)

@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.create_event(db, payload)

@router.put("/{event_id}", response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.update_event(db, event_id, payload)

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    event_service.delete_event(db, event_id)

@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, payload: AddSeatsRequest, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.add_seats(db, event_id, payload.seats)

@router.post(
    "/{event_id}/book",
    response_model=BookingOut,
    status_code=status.HTTP_201_CREATED
)
def book_event(
    event_id: int,
    payload: BookRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    return booking_service.book_tickets(
        db,
        user.id,
        event_id,
        payload.tickets,
        idempotency_key,
    )