from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, bookings, events
from app.api.routes.bookings import event_booking_router
from app.db.session import Base, engine

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Evently API", version="1.0.0", description="Event ticket booking assessment API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(bookings.router, prefix="/api")
app.include_router(event_booking_router, prefix="/api")

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
