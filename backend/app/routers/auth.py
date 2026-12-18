
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from app.database import get_db
from app.schemas.auth import RegisterRequest, UserOut, TokenOut
from app.services.auth_service import register_user, authenticate_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    return register_user(
        db, payload.name, payload.email, payload.password
    )


@router.post("/login", response_model=TokenOut)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user, token = authenticate_user(
        db, form_data.username, form_data.password
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user
    }
