
"""Add mock payment support"""

from alembic import op
import sqlalchemy as sa


revision = "a84f19c2d731"
down_revision = "dfacd4d5824e"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint(
        "ck_booking_status_valid",
        "bookings",
        type_="check",
    )

    op.create_check_constraint(
        "ck_booking_status_valid",
        "bookings",
        "status IN ('pending', 'confirmed', 'cancelled', 'expired')",
    )

    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "booking_id",
            sa.Integer(),
            sa.ForeignKey("bookings.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False, server_default="INR"),
        sa.Column("provider", sa.String(20), nullable=False, server_default="mock"),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("transaction_reference", sa.String(100), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("booking_id", name="uq_payment_booking_id"),
        sa.UniqueConstraint(
            "transaction_reference",
            name="uq_payments_transaction_reference",
        ),
        sa.CheckConstraint(
            "amount >= 0",
            name="ck_payment_amount_nonnegative",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'succeeded', 'failed', 'expired')",
            name="ck_payment_status_valid",
        ),
    )

    op.create_index(
        "ix_payments_booking_id",
        "payments",
        ["booking_id"],
    )


def downgrade():
    op.drop_index("ix_payments_booking_id", table_name="payments")
    op.drop_table("payments")

    op.drop_constraint(
        "ck_booking_status_valid",
        "bookings",
        type_="check",
    )

    op.create_check_constraint(
        "ck_booking_status_valid",
        "bookings",
        "status IN ('confirmed', 'cancelled')",
    )
