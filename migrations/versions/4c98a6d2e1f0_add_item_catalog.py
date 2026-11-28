"""add reusable sales item catalog

Revision ID: 4c98a6d2e1f0
Revises: 3b71dc2d4a8e
Create Date: 2026-11-03
"""

from alembic import op
import sqlalchemy as sa


revision = "4c98a6d2e1f0"
down_revision = "3b71dc2d4a8e"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "item_catalog",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("description", sa.String(length=300), nullable=False, unique=True),
        sa.Column("hsn_sac", sa.String(length=30)), sa.Column("unit", sa.String(length=20), nullable=False),
        sa.Column("unit_price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_item_catalog_description", "item_catalog", ["description"], unique=True)


def downgrade():
    op.drop_index("ix_item_catalog_description", table_name="item_catalog")
    op.drop_table("item_catalog")
