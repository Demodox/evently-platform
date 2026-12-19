
from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.booking import BookRequest, BookingOut
from app.schemas.payment import (
    CheckoutResponse,
    MockPaymentRequest,
    PaymentOut,
)
from app.services.payment_service import (
    create_checkout,
    process_mock_payment,
)

router = APIRouter(prefix="/api", tags=["Payments"])


@router.post(
    "/events/{event_id}/checkout",
    response_model=CheckoutResponse,
)
def checkout(
    event_id: int,
    request: BookRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking, payment = create_checkout(
        db=db,
        user_id=current_user.id,
        event_id=event_id,
        tickets=request.tickets,
        idempotency_key=idempotency_key,
    )

    return {
        "booking": booking,
        "payment": payment,
    }


@router.post(
    "/payments/{payment_id}/process",
    response_model=PaymentOut,
)
def process_payment(
    payment_id: int,
    request: MockPaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return process_mock_payment(
        db=db,
        user_id=current_user.id,
        payment_id=payment_id,
        outcome=request.outcome,
    )
