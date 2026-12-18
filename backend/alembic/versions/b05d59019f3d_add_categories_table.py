
"""add categories table"""

from alembic import op
import sqlalchemy as sa

revision = "b05d59019f3d"
down_revision = "ed0e7e850cc6"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Create categories table
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_categories_id",
        "categories",
        ["id"],
        unique=False,
    )

    op.create_index(
        "ix_categories_name",
        "categories",
        ["name"],
        unique=True,
    )

    # 2. Copy existing event categories into the new table
    op.execute(
        """
        INSERT INTO categories (name)
        SELECT DISTINCT category
        FROM events
        WHERE category IS NOT NULL
        """
    )

    # 3. Add the foreign key after existing categories are populated
    op.create_foreign_key(
        "fk_events_category_categories",
        "events",
        "categories",
        ["category"],
        ["name"],
        ondelete="RESTRICT",
    )


def downgrade():
    # Remove foreign key first
    op.drop_constraint(
        "fk_events_category_categories",
        "events",
        type_="foreignkey",
    )

    # Remove categories table
    op.drop_index("ix_categories_name", table_name="categories")
    op.drop_index("ix_categories_id", table_name="categories")
    op.drop_table("categories")
