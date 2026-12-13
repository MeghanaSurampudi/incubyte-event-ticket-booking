from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.domain import Event, User
from app.schemas.api import EventCreate, EventOut, EventUpdate, SeatRequest

router = APIRouter(prefix="/events", tags=["events"])

@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return db.scalars(select(Event).where(Event.starts_at > datetime.now(timezone.utc)).order_by(Event.starts_at)).all()

@router.get("/search", response_model=list[EventOut])
def search_events(q: str | None = None, category: str | None = None, venue: str | None = None,
                  date_from: datetime | None = None, date_to: datetime | None = None,
                  min_price: float | None = Query(default=None, ge=0), max_price: float | None = Query(default=None, ge=0),
                  db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    stmt = select(Event).where(Event.starts_at > datetime.now(timezone.utc))
    if q: stmt = stmt.where(Event.name.ilike("%" + q + "%"))
    if category: stmt = stmt.where(Event.category.ilike(category))
    if venue: stmt = stmt.where(Event.venue.ilike("%" + venue + "%"))
    if date_from: stmt = stmt.where(Event.starts_at >= date_from)
    if date_to: stmt = stmt.where(Event.starts_at <= date_to)
    if min_price is not None: stmt = stmt.where(Event.ticket_price >= min_price)
    if max_price is not None: stmt = stmt.where(Event.ticket_price <= max_price)
    return db.scalars(stmt.order_by(Event.starts_at)).all()

@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    if db.scalar(select(Event).where(Event.code == payload.code)):
        raise HTTPException(status_code=409, detail="Event code already exists")
    event = Event(**payload.model_dump(), available_seats=payload.total_seats)
    db.add(event); db.commit(); db.refresh(event)
    return event

@router.put("/{event_id}", response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    changes = payload.model_dump(exclude_unset=True)
    if "code" in changes and db.scalar(select(Event).where(Event.code == changes["code"], Event.id != event_id)):
        raise HTTPException(status_code=409, detail="Event code already exists")
    for key, value in changes.items(): setattr(event, key, value)
    db.commit(); db.refresh(event)
    return event

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    if event.bookings: raise HTTPException(status_code=409, detail="Events with booking history cannot be deleted")
    db.delete(event); db.commit()

@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, payload: SeatRequest, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    event.total_seats += payload.seats; event.available_seats += payload.seats
    db.commit(); db.refresh(event)
    return event
