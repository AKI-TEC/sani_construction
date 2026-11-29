"""add separate delivery terms to quotations

Revision ID: g6a7b8c9d0e1f
Revises: f5a6b7c8d9e0
"""

from alembic import op
import sqlalchemy as sa


revision = "g6a7b8c9d0e1f"
down_revision = "f5a6b7c8d9e0"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("quotations", sa.Column("delivery_terms", sa.String(length=180), nullable=True))


def downgrade():
    op.drop_column("quotations", "delivery_terms")
