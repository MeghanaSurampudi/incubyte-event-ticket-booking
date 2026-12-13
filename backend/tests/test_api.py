def register(client, email="member@example.com", password="correct-horse-123"):
    response = client.post("/api/auth/register", json={"full_name": "Test Member", "email": email, "password": password})
    assert response.status_code == 201
    return response.json()

def login(client, email="member@example.com", password="correct-horse-123"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]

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
