"""add verify resend limit fields

Revision ID: 7a0ff3f8c9e4
Revises: f21c9f8f52a1
Create Date: 2026-05-02 18:45:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7a0ff3f8c9e4"
down_revision: Union[str, Sequence[str], None] = "f21c9f8f52a1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("verify_code_sent_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "users",
        sa.Column("verify_code_last_sent_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "verify_code_last_sent_at")
    op.drop_column("users", "verify_code_sent_count")
