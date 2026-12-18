from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class BookRequest(BaseModel):
    tickets: int = Field(ge=1)

class BookingOut(BaseModel):
    id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str
    model_config = ConfigDict(from_attributes=True)

class BookingWithEvent(BookingOut):
    event_name: str
    venue: str
    event_datetime: datetime
