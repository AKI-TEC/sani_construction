"""add quotation-level HSN/SAC code

Revision ID: c8e3f5a02b21
Revises: b7d2c4e91a10
"""
from alembic import op
import sqlalchemy as sa


revision = "c8e3f5a02b21"
down_revision = "b7d2c4e91a10"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("quotations", sa.Column("hsn_sac", sa.String(length=30), nullable=True))


def downgrade():
    op.drop_column("quotations", "hsn_sac")
