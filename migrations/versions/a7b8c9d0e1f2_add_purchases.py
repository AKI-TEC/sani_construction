"""add GST-aware purchase records

Revision ID: a7b8c9d0e1f2
Revises: f5a6b7c8d9e0
"""
from alembic import op
import sqlalchemy as sa


revision = "a7b8c9d0e1f2"
down_revision = "f5a6b7c8d9e0"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "purchases",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("purchase_number", sa.String(length=30), nullable=False),
        sa.Column("supplier_name", sa.String(length=180), nullable=False),
        sa.Column("supplier_gstin", sa.String(length=30), nullable=True),
        sa.Column("supplier_state_code", sa.String(length=5), nullable=True),
        sa.Column("supplier_invoice_number", sa.String(length=80), nullable=True),
        sa.Column("purchase_date", sa.Date(), nullable=False),
        sa.Column("tax_mode", sa.String(length=20), nullable=False),
        sa.Column("taxable_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("tax_rate", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("tax_amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("total", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("purchase_number"),
    )
    with op.batch_alter_table("purchases") as batch_op:
        batch_op.create_index("ix_purchases_purchase_number", ["purchase_number"], unique=False)
        batch_op.create_index("ix_purchases_purchase_date", ["purchase_date"], unique=False)
        batch_op.create_index("ix_purchases_supplier_name", ["supplier_name"], unique=False)


def downgrade():
    op.drop_table("purchases")
