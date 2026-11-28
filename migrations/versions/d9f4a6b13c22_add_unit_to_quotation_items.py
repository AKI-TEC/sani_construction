"""add unit to quotation items

Revision ID: d9f4a6b13c22
Revises: c8e3f5a02b21
"""
from alembic import op
import sqlalchemy as sa


revision = "d9f4a6b13c22"
down_revision = "c8e3f5a02b21"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("quotation_items", sa.Column("unit", sa.String(length=20), nullable=True))
    op.execute("UPDATE quotation_items SET unit = 'PCS' WHERE unit IS NULL")
    op.alter_column("quotation_items", "unit", existing_type=sa.String(length=20), nullable=False)


def downgrade():
    op.drop_column("quotation_items", "unit")
