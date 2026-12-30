"""add_goal_dates

Revision ID: c3b7e91d4a20
Revises: dafb06a9c48e
Create Date: 2026-12-31 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'c3b7e91d4a20'
down_revision: Union[str, Sequence[str], None] = 'dafb06a9c48e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def add_goal_date_columns():
    op.execute('''
    ALTER TABLE `goals`
        ADD COLUMN `goal_start_date` VARCHAR(10) DEFAULT NULL,
        ADD COLUMN `goal_target_date` VARCHAR(10) DEFAULT NULL;
    ''')


def drop_goal_date_columns():
    op.execute('''
    ALTER TABLE `goals`
        DROP COLUMN `goal_start_date`,
        DROP COLUMN `goal_target_date`;
    ''')


def upgrade() -> None:
    """Upgrade schema."""
    add_goal_date_columns()


def downgrade() -> None:
    """Downgrade schema."""
    drop_goal_date_columns()
