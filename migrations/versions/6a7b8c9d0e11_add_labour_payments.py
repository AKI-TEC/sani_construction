"""add labour payment ledger"""
from alembic import op
import sqlalchemy as sa

revision = "6a7b8c9d0e11"
down_revision = "f3e4a5b6c7d8"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("labour_payments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("labour_id", sa.Integer(), nullable=False),
        sa.Column("payment_date", sa.Date(), nullable=False),
        sa.Column("amount", sa.Numeric(14, 2), nullable=False),
        sa.Column("payment_type", sa.String(20), nullable=False),
        sa.Column("note", sa.String(255)),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["labour_id"], ["labours.id"]),
        sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_labour_payments_labour_id", "labour_payments", ["labour_id"])
    op.create_index("ix_labour_payments_payment_date", "labour_payments", ["payment_date"])

def downgrade():
    op.drop_index("ix_labour_payments_payment_date", table_name="labour_payments")
    op.drop_index("ix_labour_payments_labour_id", table_name="labour_payments")
    op.drop_table("labour_payments")
