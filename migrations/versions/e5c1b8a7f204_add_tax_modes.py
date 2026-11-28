"""add GST and CGST/SGST tax modes

Revision ID: e5c1b8a7f204
Revises: d9f4a6b13c22
"""
from alembic import op
import sqlalchemy as sa


revision = "e5c1b8a7f204"
down_revision = "d9f4a6b13c22"
branch_labels = None
depends_on = None


def upgrade():
    for table in ("quotations", "sales_orders", "invoices"):
        op.add_column(table, sa.Column("tax_mode", sa.String(length=20), nullable=False, server_default="gst"))
        op.add_column(table, sa.Column("cgst_rate", sa.Numeric(6, 2), nullable=False, server_default="0"))
        op.add_column(table, sa.Column("sgst_rate", sa.Numeric(6, 2), nullable=False, server_default="0"))


def downgrade():
    for table in ("invoices", "sales_orders", "quotations"):
        op.drop_column(table, "sgst_rate")
        op.drop_column(table, "cgst_rate")
        op.drop_column(table, "tax_mode")
