
"""Allow cancelled payment status"""

from alembic import op


revision = "GENERATE_A_NEW_ID"
down_revision = "a84f19c2d731"
branch_labels = None
depends_on = None

def upgrade():
    op.drop_constraint(
        "ck_payment_status_valid",
        "payments",
        type_="check",
    )

    op.create_check_constraint(
        "ck_payment_status_valid",
        "payments",
        "status IN ('pending', 'succeeded', 'failed', 'expired', 'cancelled')",
    )


def downgrade():
    op.drop_constraint(
        "ck_payment_status_valid",
        "payments",
        type_="check",
    )

    op.create_check_constraint(
        "ck_payment_status_valid",
        "payments",
        "status IN ('pending', 'succeeded', 'failed', 'expired')",
    )
