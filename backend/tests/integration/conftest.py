
import os
from uuid import uuid4
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, text, select
from sqlalchemy.orm import sessionmaker

from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking
from app.models.category import Category


@pytest.fixture(scope="session")
def pg_engine():
    database_url = os.getenv("EVENTLY_TEST_DATABASE_URL")

    if not database_url:
        pytest.skip("EVENTLY_TEST_DATABASE_URL is not configured")

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
    )

    try:
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar()

            if database_name != "evently_test":
                pytest.fail(f"Unsafe database target: {database_name}")

            revision = connection.execute(
                text("SELECT version_num FROM alembic_version")
            ).scalar()

            if revision != "GENERATE_A_NEW_ID":
                pytest.fail(
                    f"Unexpected migration revision: {revision}"
                )

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def pg_session_factory(pg_engine):
    return sessionmaker(
        bind=pg_engine,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest.fixture
def pg_create_scenario(pg_session_factory):
    def create_scenario(available_seats=10, user_count=1):
        unique_id = uuid4().hex

        with pg_session_factory() as db:
            category = db.scalar(
                select(Category).where(Category.name == "concert")
            )

            if category is None:
                category = Category(name="concert")
                db.add(category)
                db.flush()

            users = [
                User(
                    name=f"Integration User {i}",
                    email=f"{unique_id}_{i}@example.com",
                    hashed_password="integration-test-hash",
                    role="user",
                )
                for i in range(user_count)
            ]

            event = Event(
                event_code=f"TEST-{unique_id}",
                name="Concurrency Test Event",
                venue="Integration Test Venue",
                category="concert",
                event_datetime=datetime.now(timezone.utc)
                + timedelta(days=30),
                ticket_price=500,
                total_seats=available_seats,
                available_seats=available_seats,
            )

            db.add_all(users)
            db.add(event)
            db.commit()

            for user in users:
                db.refresh(user)

            db.refresh(event)

            return [user.id for user in users], event.id

    return create_scenario


@pytest.fixture
def pg_cleanup(pg_session_factory):
    records = {"users": [], "events": []}

    def register(user_ids, event_id):
        records["users"].extend(user_ids)
        records["events"].append(event_id)

    yield register

    with pg_session_factory() as db:
        for event_id in records["events"]:
            db.query(Booking).filter(
                Booking.event_id == event_id
            ).delete(synchronize_session=False)

            db.query(Event).filter(
                Event.id == event_id
            ).delete(synchronize_session=False)

        for user_id in records["users"]:
            db.query(User).filter(
                User.id == user_id
            ).delete(synchronize_session=False)

        db.commit()
