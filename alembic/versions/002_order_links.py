"""Add sales order due date and production order sales reference

Revision ID: 002_order_links
Revises: 001_initial_schema

"""
from alembic import op
import sqlalchemy as sa

revision = "002_order_links"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None


def _columns(table: str) -> set[str]:
    return {column["name"] for column in sa.inspect(op.get_bind()).get_columns(table)}


# The app also creates tables on startup, so a new database may already have these columns.
def upgrade() -> None:
    if "due_date" not in _columns("sales_orders"):
        op.add_column("sales_orders", sa.Column("due_date", sa.Date(), nullable=True))
    if "sales_order_number" not in _columns("production_orders"):
        op.add_column("production_orders", sa.Column("sales_order_number", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("production_orders", "sales_order_number")
    op.drop_column("sales_orders", "due_date")
