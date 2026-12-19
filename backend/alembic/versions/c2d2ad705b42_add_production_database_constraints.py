
"""Add production database constraints"""

from alembic import op
import sqlalchemy as sa

revision = "c2d2ad705b42"
down_revision = "b05d59019f3d"
branch_labels = None
depends_on = None


def upgrade():
    # User role validation
    op.create_check_constraint(
        "ck_user_role_valid",
        "users",
        "role IN ('user', 'admin')",
    )

    # Booking validation
    op.create_check_constraint(
        "ck_booking_total_price_nonnegative",
        "bookings",
        "total_price >= 0",
    )

    op.create_check_constraint(
        "ck_booking_status_valid",
        "bookings",
        "status IN ('confirmed', 'cancelled')",
    )

    # Event seat validation
    op.drop_constraint(
        "ck_event_total_seats_nonnegative",
        "events",
        type_="check",
    )

    op.create_check_constraint(
        "ck_event_total_seats_positive",
        "events",
        "total_seats >= 1",
    )

    # Ensure timestamps cannot be NULL
    op.alter_column(
        "users",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
    )

    op.alter_column(
        "events",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
    )

    op.alter_column(
        "bookings",
        "booked_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
    )


def downgrade():
    op.alter_column(
        "bookings",
        "booked_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
    )

    op.alter_column(
        "events",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
    )

    op.alter_column(
        "users",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
    )

    op.drop_constraint(
        "ck_event_total_seats_positive",
        "events",
        type_="check",
    )

    op.create_check_constraint(
        "ck_event_total_seats_nonnegative",
        "events",
        "total_seats >= 0",
    )

    op.drop_constraint(
        "ck_booking_status_valid",
        "bookings",
        type_="check",
    )

    op.drop_constraint(
        "ck_booking_total_price_nonnegative",
        "bookings",
        type_="check",
    )

    op.drop_constraint(
        "ck_user_role_valid",
        "users",
        type_="check",
    )
