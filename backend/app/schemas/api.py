from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class EventCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(default="", max_length=2000)
    venue: str = Field(min_length=2, max_length=180)
    category: str = Field(min_length=2, max_length=50)
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    total_seats: int = Field(ge=1, strict=True)
    image_url: str | None = None

class EventUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=2, max_length=40)
    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    venue: str | None = None
    category: str | None = None
    starts_at: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    image_url: str | None = None

class EventOut(BaseModel):
    id: int
    code: str
    name: str
    description: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    total_seats: int
    available_seats: int
    image_url: str | None
    model_config = ConfigDict(from_attributes=True)

class TicketRequest(BaseModel):
    tickets: int = Field(ge=1, strict=True)

class SeatRequest(BaseModel):
    seats: int = Field(ge=1)

class BookingOut(BaseModel):
    id: int
    event_id: int
    tickets: int
    total_price: float
    status: str
    booked_at: datetime
    event: EventOut
    model_config = ConfigDict(from_attributes=True)
