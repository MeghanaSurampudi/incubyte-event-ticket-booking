from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.domain import Booking, Event, User
from app.schemas.api import BookingOut, TicketRequest
from app.services.booking import BookingError, BookingService

router = APIRouter(prefix="/bookings", tags=["bookings"])
event_booking_router = APIRouter(prefix="/events", tags=["bookings"])

@router.get("/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Booking).options(joinedload(Booking.event)).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc())
    return db.scalars(stmt).unique().all()

@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    booking = db.scalar(select(Booking).options(joinedload(Booking.event)).where(Booking.id == booking_id))
    if not booking: raise HTTPException(status_code=404, detail="Booking not found")
    try: BookingService.cancel(booking, booking.event, user)
    except BookingError as exc: raise HTTPException(status_code=400, detail=str(exc))
    db.commit(); db.refresh(booking)
    return booking

@event_booking_router.post("/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def book_event(event_id: int, payload: TicketRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    event = db.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    try: booking = BookingService.book(event, user, payload.tickets)
    except BookingError as exc: raise HTTPException(status_code=400, detail=str(exc))
    db.add(booking); db.commit(); db.refresh(booking)
    return booking
