"""add email verify fields to users

Revision ID: f21c9f8f52a1
Revises: 0d55bc9bf05c
Create Date: 2026-05-02 18:10:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f21c9f8f52a1"
down_revision: Union[str, Sequence[str], None] = "0d55bc9bf05c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("is_activate", sa.Boolean(), nullable=False, server_default=sa.text("0")))
    op.add_column("users", sa.Column("verify_code", sa.String(length=4), nullable=True))
    op.add_column("users", sa.Column("verify_code_expires_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "verify_code_expires_at")
    op.drop_column("users", "verify_code")
    op.drop_column("users", "is_activate")