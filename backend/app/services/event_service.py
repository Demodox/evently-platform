from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.event import Event

def create_event(db: Session, data):
    if db.scalar(select(Event).where(Event.event_code == data.event_code)):
        raise HTTPException(status_code=409, detail="Event code already exists")
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

def search_events(db: Session, name=None, venue=None, category=None, start_date=None,
                  end_date=None, min_price=None, max_price=None):
    now = datetime.now(timezone.utc)
    stmt = select(Event).where(Event.event_datetime > now)
    if name:
        stmt = stmt.where(Event.name.ilike(f"%{name}%"))
    if venue:
        stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
    if category:
        stmt = stmt.where(Event.category.ilike(category))
    if start_date:
        stmt = stmt.where(Event.event_datetime >= start_date)
    if end_date:
        stmt = stmt.where(Event.event_datetime <= end_date)
    if min_price is not None:
        stmt = stmt.where(Event.ticket_price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Event.ticket_price <= max_price)
    return list(db.scalars(stmt.order_by(Event.event_datetime)))

def update_event(db: Session, event_id: int, data):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    changes = data.model_dump(exclude_unset=True)
    new_code = changes.get("event_code")
    if new_code and new_code != event.event_code:
        duplicate = db.scalar(select(Event).where(Event.event_code == new_code, Event.id != event_id))
        if duplicate:
            raise HTTPException(status_code=409, detail="Event code already exists")
    new_total = changes.get("total_seats")
    if new_total is not None:
        booked = event.total_seats - event.available_seats
        if new_total < booked:
            raise HTTPException(status_code=409, detail="Total seats cannot be less than already booked seats")
        changes["available_seats"] = new_total - booked
    for key, value in changes.items():
        setattr(event, key, value)
    db.commit()
    db.refresh(event)
    return event

def delete_event(db: Session, event_id: int):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.bookings:
        raise HTTPException(status_code=409, detail="Cannot delete an event with booking history")
    db.delete(event)
    db.commit()

def add_seats(db: Session, event_id: int, seats: int):
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    event.total_seats += seats
    event.available_seats += seats
    db.commit()
    db.refresh(event)
    return event
