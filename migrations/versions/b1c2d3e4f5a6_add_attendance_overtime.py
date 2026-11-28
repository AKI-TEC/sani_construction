"""add attendance overtime

Revision ID: b1c2d3e4f5a6
Revises: a7b8c9d0e1f2
"""
from alembic import op
import sqlalchemy as sa

revision = "b1c2d3e4f5a6"
down_revision = "a7b8c9d0e1f2"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("attendance", sa.Column("overtime_hours", sa.Numeric(precision=4, scale=1), nullable=False, server_default="0"))

def downgrade():
    op.drop_column("attendance", "overtime_hours")
