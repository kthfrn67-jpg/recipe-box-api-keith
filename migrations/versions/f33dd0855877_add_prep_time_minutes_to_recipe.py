"""add prep_time_minutes to recipe

Revision ID: f33dd0855877
Revises: 2adce45941b0
Create Date: 2026-12-05 22:27:34.916203

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f33dd0855877'
down_revision = '2adce45941b0'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.add_column(sa.Column('prep_time_minutes', sa.Integer(), nullable=True))


def downgrade():
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.drop_column('prep_time_minutes')