"""add customers and sales document fields

Revision ID: 3b71dc2d4a8e
Revises: f3e4a5b6c7d8
Create Date: 2026-11-03
"""

from alembic import op
import sqlalchemy as sa


revision = "3b71dc2d4a8e"
down_revision = "f3e4a5b6c7d8"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=180), nullable=False, unique=True),
        sa.Column("email", sa.String(length=255)), sa.Column("phone", sa.String(length=50)),
        sa.Column("billing_address", sa.Text()), sa.Column("gstin", sa.String(length=30)),
        sa.Column("state", sa.String(length=100)), sa.Column("state_code", sa.String(length=5)),
        sa.Column("shipping_name", sa.String(length=180)), sa.Column("shipping_address", sa.Text()),
        sa.Column("shipping_gstin", sa.String(length=30)), sa.Column("shipping_state", sa.String(length=100)),
        sa.Column("shipping_state_code", sa.String(length=5)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_customers_name", "customers", ["name"], unique=True)
    for name, column in (
        ("customer_address", sa.Text()), ("customer_gstin", sa.String(length=30)), ("customer_state", sa.String(length=100)), ("customer_state_code", sa.String(length=5)),
        ("shipping_name", sa.String(length=180)), ("shipping_address", sa.Text()), ("shipping_gstin", sa.String(length=30)), ("shipping_state", sa.String(length=100)), ("shipping_state_code", sa.String(length=5)),
        ("buyer_order_number", sa.String(length=100)), ("buyer_order_date", sa.Date()), ("delivery_note", sa.String(length=100)), ("delivery_note_date", sa.Date()),
        ("dispatch_doc_no", sa.String(length=100)), ("dispatched_through", sa.String(length=120)), ("destination", sa.String(length=180)), ("payment_terms", sa.String(length=180)),
    ):
        op.add_column("quotations", sa.Column(name, column))


def downgrade():
    for name in ("payment_terms", "destination", "dispatched_through", "dispatch_doc_no", "delivery_note_date", "delivery_note", "buyer_order_date", "buyer_order_number", "shipping_state_code", "shipping_state", "shipping_gstin", "shipping_address", "shipping_name", "customer_state_code", "customer_state", "customer_gstin", "customer_address"):
        op.drop_column("quotations", name)
    op.drop_index("ix_customers_name", table_name="customers")
    op.drop_table("customers")
