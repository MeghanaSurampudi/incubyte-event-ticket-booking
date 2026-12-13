# Evently — Event Ticket Booking System

A full-stack event discovery and ticket booking application built for the **Incubyte TDD Kata** using React, Tailwind CSS, FastAPI, SQLAlchemy, and SQLite.

> **Assessment integrity:** This is a fresh repository created for this assessment. AI assistance is disclosed below and in AI-assisted commit trailers. The candidate must review, run, test, understand, and verify the implementation before submission. Do not claim tests or deployment have passed until verified.

## Features

- Registration and login with JWT bearer authentication.
- Password hashing with PBKDF2-HMAC-SHA256.
- Admin-only event creation, editing, deletion, and seat additions.
- Upcoming event listing and search by name, venue, category, date range, and price range.
- Ticket booking with inventory validation and price snapshots.
- Booking history and owner-only cancellation before an event starts.
- Persistent SQLite storage through SQLAlchemy.
- Responsive React single-page application.
- Pytest service and API tests; GitHub Actions workflow for backend tests and frontend build.

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS 4, Lucide |
| Backend | Python 3.11+, FastAPI, Pydantic 2 |
| Database | SQLite, SQLAlchemy 2 |
| Authentication | JWT HS256, PBKDF2 password hashing |
| Tests | Pytest, FastAPI TestClient, HTTPX |

## Structure

```text
backend/app/api/routes/  auth, events, bookings
backend/app/core/        configuration and security
backend/app/db/          SQLAlchemy engine and sessions
backend/app/models/      User, Event, Booking tables
backend/app/schemas/     request/response validation
backend/app/services/    booking business rules
backend/app/create_admin.py
backend/tests/           service and API tests
frontend/src/services/   API client and session helpers
frontend/src/styles/     responsive design
frontend/src/App.jsx     SPA views and interactions
prompts/                 original AI conversation exports
screenshots/             screenshots from verified app
```

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set SECRET_KEY to a long random value in .env.
uvicorn app.main:app --reload
```

API: `http://localhost:8000`; Swagger: `http://localhost:8000/docs`; health: `http://localhost:8000/health`.

### Create the first administrator

In another terminal, activate the same backend virtual environment and run:

```bash
cd backend
python -m app.create_admin
```

The command securely prompts for email, name, and password. There is no hard-coded default admin. Public registration always creates a regular user. Keep administrator credentials private.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend defaults to `http://localhost:8000/api`. Copy `frontend/.env.example` to `frontend/.env` to change `VITE_API_URL`.

### Tests

```bash
cd backend
pip install -r requirements.txt
python -m pytest -q
```

Run the production frontend build with `cd frontend && npm install && npm run build`. Record actual command output and environment versions in `docs/TEST_REPORT.md`. No passing result is claimed until the commands have been run.

## API overview

All routes are prefixed with `/api`. Protected routes require `Authorization: Bearer <access_token>`.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Register regular user |
| POST | `/auth/login` | Public | Obtain JWT |
| GET | `/events` | Authenticated | List upcoming events |
| GET | `/events/search` | Authenticated | Search/filter events |
| POST | `/events` | Admin | Create event |
| PUT | `/events/{id}` | Admin | Update event |
| DELETE | `/events/{id}` | Admin | Delete event without booking history |
| POST | `/events/{id}/add-seats` | Admin | Add seats |
| POST | `/events/{id}/book` | Authenticated | Book tickets |
| GET | `/bookings/me` | Authenticated | View own bookings |
| POST | `/bookings/{id}/cancel` | Booking owner | Cancel before event starts |

## Business rules

- Event codes are unique; duplicate create/update attempts are rejected.
- Ticket count must be a positive integer and cannot exceed available seats.
- Events that have started cannot be booked.
- Each booking stores user, event, ticket count, booking time, status, and the total price at booking time.
- Only the booking owner can cancel, and only before the event starts.
- Cancellation marks the booking cancelled and restores its seats; repeated cancellation is rejected.
- Admin-only mutations are protected by role checks; users cannot self-assign the admin role during registration.

## My AI Usage

I used **ChatGPT (OpenAI)** as an AI assistant to help translate the assessment brief into a project structure, discuss a FastAPI/React/SQLite architecture, draft initial scaffolding, identify endpoint and business-rule gaps, and suggest tests and documentation. AI-generated suggestions are not assumed to be correct. I am responsible for reviewing the code, running the application and tests, validating edge cases, and understanding the implementation before submission.

AI accelerated initial scaffolding and helped surface edge cases, but it can also make incorrect assumptions or introduce defects. I need to verify behavior locally, inspect test results, and be prepared to explain design decisions and corrections during the interview. AI-assisted commits include co-author trailers as requested by the assessment.

## Mandatory AI conversation history

The assessment requires **complete, unedited exports of every AI session used for this assessment** in `prompts/` (or public share links). A summary is not an acceptable substitute. Export this ChatGPT conversation using the original export/share mechanism and put the original file in `prompts/`. If the client cannot export it, follow the assessment's stated fallback and paste the complete conversation without summarizing or rewriting it. Redact credentials, personal information, and local file paths only as permitted. Include every assessment-related session before submitting.

## Screenshots and test report

Add screenshots captured from the verified running application to `screenshots/`. Record real backend test output, frontend build output, date, and environment versions in `docs/TEST_REPORT.md`. Do not describe the app as deployed or tests as passing until verified.

## Development approach

The initial booking-rule tests were committed before the booking service implementation. Continue with Red-Green-Refactor: add a focused failing test, implement the smallest change to pass it, refactor, and commit with a descriptive message.

## Submission checklist

- [ ] Run backend tests and record actual results.
- [ ] Run `npm run build` and fix all frontend errors.
- [ ] Verify all required API and business-rule scenarios.
- [ ] Verify user and admin workflows in a browser.
- [ ] Add screenshots of the running app.
- [ ] Add complete, unedited AI conversation exports for every assessment session to `prompts/`.
- [ ] Review all code and be able to explain it in the interview.
- [ ] Confirm the repository is public and share its URL.

## Production hardening

Before production use, configure a high-entropy secret through a secret manager, restrict CORS to the deployed frontend origin, serve over HTTPS, use a production database with backups, and add rate limiting, logging, monitoring, migrations, and concurrency testing appropriate to the expected booking load.
