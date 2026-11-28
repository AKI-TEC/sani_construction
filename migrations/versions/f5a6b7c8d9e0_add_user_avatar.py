"""add user avatar path

Revision ID: f5a6b7c8d9e0
Revises: 8c9d0e1f2a33
"""
from alembic import op
import sqlalchemy as sa


revision = "f5a6b7c8d9e0"
down_revision = "8c9d0e1f2a33"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("avatar_path", sa.String(length=255), nullable=True))


def downgrade():
    op.drop_column("users", "avatar_path")
