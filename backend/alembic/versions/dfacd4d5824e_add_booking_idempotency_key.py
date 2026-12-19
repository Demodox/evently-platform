
"""Add booking idempotency key"""

from alembic import op
import sqlalchemy as sa

revision = "dfacd4d5824e"
down_revision = "c2d2ad705b42"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "bookings",
        sa.Column("idempotency_key", sa.String(length=255), nullable=True),
    )

    op.create_unique_constraint(
        "uq_booking_user_idempotency_key",
        "bookings",
        ["user_id", "idempotency_key"],
    )


def downgrade():
    op.drop_constraint(
        "uq_booking_user_idempotency_key",
        "bookings",
        type_="unique",
    )

    op.drop_column("bookings", "idempotency_key")
