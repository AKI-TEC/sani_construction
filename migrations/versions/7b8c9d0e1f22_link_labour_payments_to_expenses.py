"""link labour payments to the expense ledger"""
from alembic import op
import sqlalchemy as sa


revision = "7b8c9d0e1f22"
down_revision = "6a7b8c9d0e11"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("labour_payments", schema=None) as batch_op:
        batch_op.add_column(sa.Column("expense_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key("fk_labour_payments_expense_id", "expenses", ["expense_id"], ["id"])
        batch_op.create_index("ix_labour_payments_expense_id", ["expense_id"], unique=True)


def downgrade():
    with op.batch_alter_table("labour_payments", schema=None) as batch_op:
        batch_op.drop_index("ix_labour_payments_expense_id")
        batch_op.drop_constraint("fk_labour_payments_expense_id", type_="foreignkey")
        batch_op.drop_column("expense_id")
