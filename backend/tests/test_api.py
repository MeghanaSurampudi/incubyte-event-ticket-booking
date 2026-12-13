from datetime import datetime, timedelta, timezone
from app.core.security import create_access_token, hash_password
from app.db.session import SessionLocal
from app.models.domain import User

def register(client, email="member@example.com", password="correct-horse-123"):
    response = client.post("/api/auth/register", json={"full_name": "Test Member", "email": email, "password": password})
    assert response.status_code == 201
    return response.json()

def login(client, email="member@example.com", password="correct-horse-123"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]

def make_admin_token():
    with SessionLocal() as db:
        admin = User(full_name="Test Admin", email="admin@example.com", password_hash=hash_password("admin-password-123"), role="admin")
        db.add(admin); db.commit(); db.refresh(admin)
        return create_access_token(str(admin.id))

def test_register_login_and_authenticated_event_listing(client):
    register(client)
    token = login(client)
    response = client.get("/api/events", headers={"Authorization": "Bearer " + token})
    assert response.status_code == 200
    assert response.json() == []

def test_duplicate_registration_is_rejected(client):
    register(client)
    response = client.post("/api/auth/register", json={"full_name": "Another Member", "email": "member@example.com", "password": "correct-horse-123"})
    assert response.status_code == 409

def test_event_endpoints_require_authentication(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/bookings/me").status_code == 401

def test_user_cannot_create_admin_event(client):
    register(client)
    token = login(client)
    payload = {"code":"SHOW-1","name":"Live Show","venue":"Hyderabad","category":"concert","starts_at":(datetime.now(timezone.utc)+timedelta(days=4)).isoformat(),"ticket_price":500,"total_seats":20}
    response = client.post("/api/events", json=payload, headers={"Authorization":"Bearer " + token})
    assert response.status_code == 403

def test_admin_can_create_event_and_member_can_book_and_cancel(client):
    register(client)
    member_token = login(client)
    admin_token = make_admin_token()
    headers = {"Authorization":"Bearer " + admin_token}
    payload = {"code":"SHOW-1","name":"Live Show","venue":"Hyderabad","category":"concert","starts_at":(datetime.now(timezone.utc)+timedelta(days=4)).isoformat(),"ticket_price":500,"total_seats":20}
    created = client.post("/api/events", json=payload, headers=headers)
    assert created.status_code == 201
    event = created.json()
    duplicate = client.post("/api/events", json=payload, headers=headers)
    assert duplicate.status_code == 409
    booking = client.post("/api/events/{}/book".format(event["id"]), json={"tickets":3}, headers={"Authorization":"Bearer " + member_token})
    assert booking.status_code == 201
    assert booking.json()["total_price"] == 1500
    assert booking.json()["event"]["available_seats"] == 17
    booking_id = booking.json()["id"]
    cancelled = client.post("/api/bookings/{}/cancel".format(booking_id), headers={"Authorization":"Bearer " + member_token})
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    event_after = client.get("/api/events", headers={"Authorization":"Bearer " + member_token}).json()[0]
    assert event_after["available_seats"] == 20
