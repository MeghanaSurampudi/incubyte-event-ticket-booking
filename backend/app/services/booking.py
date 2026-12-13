from datetime import datetime, timezone
from app.models.domain import Booking, Event, User

class BookingError(ValueError):
    pass

def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)

class BookingService:
    @staticmethod
    def book(event: Event, user: User, tickets: int) -> Booking:
        if isinstance(tickets, bool) or not isinstance(tickets, int) or tickets < 1:
            raise BookingError("Ticket count must be a whole number of at least 1.")
        if _as_utc(event.starts_at) <= datetime.now(timezone.utc):
            raise BookingError("This event has already started.")
        if tickets > event.available_seats:
            raise BookingError("Not enough seats are available.")
        event.available_seats -= tickets
        return Booking(event=event, user=user, tickets=tickets,
                       total_price=round(float(event.ticket_price) * tickets, 2), status="confirmed")

    @staticmethod
    def cancel(booking: Booking, event: Event, user: User) -> None:
        owner_id = booking.user_id if booking.user_id is not None else getattr(booking.user, "id", None)
        if owner_id is not None and user.id != owner_id:
            raise BookingError("You can only cancel your own booking.")
        if booking.status == "cancelled":
            raise BookingError("This booking has already been cancelled.")
        if _as_utc(event.starts_at) <= datetime.now(timezone.utc):
            raise BookingError("Bookings cannot be cancelled after the event starts.")
        booking.status = "cancelled"
        event.available_seats += booking.tickets
