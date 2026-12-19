
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.schemas.booking import BookingOut


class PaymentOut(BaseModel):
    id: int
    booking_id: int
    amount: Decimal
    currency: str
    provider: str
    status: str
    transaction_reference: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CheckoutResponse(BaseModel):
    booking: BookingOut
    payment: PaymentOut


class MockPaymentRequest(BaseModel):
    outcome: Literal["success", "failure"]
