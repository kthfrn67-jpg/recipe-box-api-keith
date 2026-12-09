"""add user bio

Revision ID: 104e9e540b77
Revises: f33dd0855877
Create Date: 2026-12-06 22:44:23.733281

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '104e9e540b77'
down_revision = 'f33dd0855877'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('bio', sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('bio')
        