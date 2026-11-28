"""add HSN/SAC code to quotation items

Revision ID: b7d2c4e91a10
Revises: a4f8c91d2e10
"""
from alembic import op
import sqlalchemy as sa


revision = "b7d2c4e91a10"
down_revision = "a4f8c91d2e10"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("quotation_items", sa.Column("hsn_sac", sa.String(length=30), nullable=True))


def downgrade():
    op.drop_column("quotation_items", "hsn_sac")
