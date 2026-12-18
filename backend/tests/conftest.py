import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough")
os.environ.setdefault("FRONTEND_ORIGIN", "http://localhost:5173")

from app.database import Base, get_db
from app.main import app
from app.models import User, Event
from app.core.security import hash_password

@pytest.fixture()
def db_session():
    engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture()
def user(db_session):
    obj = User(name="Test User", email="user@example.com", hashed_password=hash_password("Password123!"), role="user")
    db_session.add(obj); db_session.commit(); db_session.refresh(obj)
    return obj

@pytest.fixture()
def admin(db_session):
    obj = User(name="Admin User", email="admin@example.com", hashed_password=hash_password("Password123!"), role="admin")
    db_session.add(obj); db_session.commit(); db_session.refresh(obj)
    return obj

@pytest.fixture()
def user_token(client, user):
    r = client.post(
        "/api/auth/login",
        data={
            "username": "user@example.com",
            "password": "Password123!"
        }
    )
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


@pytest.fixture()
def admin_token(client, admin):
    r = client.post(
        "/api/auth/login",
        data={
            "username": "admin@example.com",
            "password": "Password123!"
        }
    )
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

@pytest.fixture()
def event(db_session):
    from datetime import datetime, timedelta, timezone
    from decimal import Decimal
    obj = Event(event_code="EVT-001", name="Future Concert", venue="City Arena",
                category="concert", event_datetime=datetime.now(timezone.utc)+timedelta(days=30),
                ticket_price=Decimal("500.00"), total_seats=10, available_seats=10)
    db_session.add(obj); db_session.commit(); db_session.refresh(obj)
    return obj
