from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator

class EventCreate(BaseModel):
    event_code: str = Field(min_length=2, max_length=50)
    name: str = Field(min_length=2, max_length=200)
    venue: str = Field(min_length=2, max_length=200)
    category: str = Field(min_length=2, max_length=50)
    event_datetime: datetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    total_seats: int = Field(ge=1)
    available_seats: int = Field(ge=0)

    @field_validator("available_seats")
    @classmethod
    def available_not_above_total(cls, value, info):
        total = info.data.get("total_seats")
        if total is not None and value > total:
            raise ValueError("available_seats cannot exceed total_seats")
        return value

class EventUpdate(BaseModel):
    event_code: str | None = Field(default=None, min_length=2, max_length=50)
    name: str | None = Field(default=None, min_length=2, max_length=200)
    venue: str | None = Field(default=None, min_length=2, max_length=200)
    category: str | None = Field(default=None, min_length=2, max_length=50)
    event_datetime: datetime | None = None
    ticket_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    total_seats: int | None = Field(default=None, ge=1)

class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1)

class EventOut(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    total_seats: int
    available_seats: int
    model_config = ConfigDict(from_attributes=True)
