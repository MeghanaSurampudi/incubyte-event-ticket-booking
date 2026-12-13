from datetime import datetime, timedelta, timezone

import pytest

from app.services.booking import BookingService, BookingError
from app.models.domain import Event, User, Booking


def make_event(**overrides):
    values = dict(
        id=1, code="EVT-001", name="Test Concert", venue="Hyderabad",
        category="concert", starts_at=datetime.now(timezone.utc) + timedelta(days=2),
        ticket_price=500, total_seats=10, available_seats=10,
    )
    values.update(overrides)
    return Event(**values)


def test_booking_reduces_available_seats_and_snapshots_total_price():
    event = make_event()
    user = User(id=7, email="guest@example.com", role="user")
    booking = BookingService.book(event, user, 3)

    assert event.available_seats == 7
    assert booking.tickets == 3
    assert booking.total_price == 1500
    assert booking.status == "confirmed"


@pytest.mark.parametrize("tickets", [0, -1, 1.5, True])
def test_booking_rejects_invalid_ticket_counts_without_changing_inventory(tickets):
    event = make_event()
    user = User(id=7, email="guest@example.com", role="user")

    with pytest.raises(BookingError):
        BookingService.book(event, user, tickets)

    assert event.available_seats == 10


def test_booking_rejects_insufficient_inventory_without_changing_inventory():
    event = make_event(available_seats=2)
    user = User(id=7, email="guest@example.com", role="user")

    with pytest.raises(BookingError, match="Not enough seats"):
        BookingService.book(event, user, 3)

    assert event.available_seats == 2


def test_booking_rejects_events_that_have_already_started():
    event = make_event(starts_at=datetime.now(timezone.utc) - timedelta(minutes=1))
    user = User(id=7, email="guest@example.com", role="user")

    with pytest.raises(BookingError, match="already started"):
        BookingService.book(event, user, 1)


def test_only_owner_can_cancel_and_cancellation_restores_seats_once():
    event = make_event(available_seats=8)
    owner = User(id=7, email="guest@example.com", role="user")
    other = User(id=8, email="other@example.com", role="user")
    booking = BookingService.book(event, owner, 2)

    with pytest.raises(BookingError, match="own booking"):
        BookingService.cancel(booking, event, other)

    BookingService.cancel(booking, event, owner)
    assert booking.status == "cancelled"
    assert event.available_seats == 8

    with pytest.raises(BookingError, match="already been cancelled"):
        BookingService.cancel(booking, event, owner)

    assert event.available_seats == 8
