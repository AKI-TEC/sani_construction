"""add discount breakdown to sales documents

Revision ID: f3e4a5b6c7d8
Revises: e5c1b8a7f204
"""
from alembic import op
import sqlalchemy as sa


revision = "f3e4a5b6c7d8"
down_revision = "e5c1b8a7f204"
branch_labels = None
depends_on = None


def upgrade():
    for table in ("quotations", "sales_orders", "invoices"):
        op.add_column(table, sa.Column("discount_mode", sa.String(length=20), nullable=False, server_default="percentage"))
        op.add_column(table, sa.Column("discount_value", sa.Numeric(14, 2), nullable=False, server_default="0"))
        op.add_column(table, sa.Column("discount_amount", sa.Numeric(14, 2), nullable=False, server_default="0"))
        op.add_column(table, sa.Column("net_amount", sa.Numeric(14, 2), nullable=False, server_default="0"))
        op.execute(f"UPDATE {table} SET net_amount = subtotal WHERE net_amount = 0")


def downgrade():
    for table in ("invoices", "sales_orders", "quotations"):
        op.drop_column(table, "net_amount")
        op.drop_column(table, "discount_amount")
        op.drop_column(table, "discount_value")
        op.drop_column(table, "discount_mode")
